import csv
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from query_cli.config_loader import load_config
from query_cli.engines import QueryResult, QueryTimeout
from query_cli.intent_parser import ClarificationNeeded, parse_question
from query_cli.exporter import export_csv
from query_cli.runner import run_query
from query_cli.warehouse_config import build_query_config, load_env, write_env
from query_cli.run_artifacts import create_run_artifacts
from query_cli.scenarios import get_scenario, list_scenarios
from query_cli.sql_builder import build_sql
from query_cli.sql_validator import validate_sql


class QueryCliTest(unittest.TestCase):
    def test_build_sql_requires_start_and_end_day(self):
        scenario = get_scenario("company-gmv-month")

        with self.assertRaisesRegex(ValueError, "缺少时间范围"):
            build_sql(scenario, {"start_day": "20240101"})

    def test_build_sql_replaces_day_parameters_and_keeps_limit(self):
        scenario = get_scenario("company-gmv-month")

        sql = build_sql(
            scenario,
            {"start_day": "20240101", "end_day": "20240131", "limit": "500"},
        )

        self.assertIn("paid_time_sk BETWEEN 20240101 AND 20240131", sql)
        self.assertIn("LIMIT 500", sql)
        self.assertNotIn("${start_day}", sql)
        self.assertNotIn("${end_day}", sql)

    def test_validate_sql_rejects_missing_limit(self):
        with self.assertRaisesRegex(ValueError, "LIMIT"):
            validate_sql("SELECT * FROM dws.topic_order_detail WHERE paid_time_sk >= 20240101")

    def test_validate_sql_rejects_limit_above_standard_cap(self):
        with self.assertRaisesRegex(ValueError, "LIMIT 不能超过 10000"):
            validate_sql("SELECT * FROM dws.topic_order_detail WHERE day BETWEEN 20240101 AND 20240131 LIMIT 10001")

    def test_validate_sql_accepts_common_partition_fields(self):
        validate_sql("SELECT * FROM some_table WHERE dt BETWEEN 20240101 AND 20240131 LIMIT 10000")
        validate_sql("SELECT * FROM some_table WHERE p_date BETWEEN 20240101 AND 20240131 LIMIT 10000")
        validate_sql("SELECT * FROM some_table WHERE pt = 20240101 LIMIT 10000")

    def test_all_scenarios_render_valid_sql(self):
        for scenario_name in list_scenarios():
            with self.subTest(scenario=scenario_name):
                scenario = get_scenario(scenario_name)
                sql = build_sql(
                    scenario,
                    {"start_day": "20240101", "end_day": "20240131", "limit": "100"},
                )
                validate_sql(sql)

    def test_scenario_catalog_covers_core_business_queries(self):
        scenarios = set(list_scenarios())

        self.assertGreaterEqual(len(scenarios), 10)
        self.assertIn("regist-user-ltv", scenarios)
        self.assertIn("active-user-conversion-day", scenarios)
        self.assertIn("order-user-detail", scenarios)
        self.assertIn("channel-active-retention", scenarios)

    def test_load_config_reads_local_json(self):
        with TemporaryDirectory() as tmp_dir:
            config_path = Path(tmp_dir) / "config.json"
            config_path.write_text(
                json.dumps(
                    {
                        "starrocks": {"host": "localhost", "port": 9030},
                        "sparksql": {"db_host": "localhost", "db_port": 10010},
                    }
                ),
                encoding="utf-8",
            )

            config = load_config(config_path)

            self.assertEqual(config["starrocks"]["host"], "localhost")
            self.assertEqual(config["sparksql"]["db_port"], 10010)

    def test_export_csv_writes_rows(self):
        with TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "result.csv"

            export_csv(
                output_path,
                ["day", "cnt"],
                [{"day": "20240101", "cnt": 3}],
            )

            with output_path.open(newline="", encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))

            self.assertEqual(rows, [{"day": "20240101", "cnt": "3"}])

    def test_show_sql_cli_prints_sql(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "query_cli",
                "show-sql",
                "c-active-day",
                "--start-day",
                "20240101",
                "--end-day",
                "20240131",
                "--limit",
                "100",
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        self.assertIn("思路摘要", result.stdout)
        self.assertIn("WITH user_daily_active AS", result.stdout)
        self.assertIn("LIMIT 100", result.stdout)

    def test_parse_question_extracts_ltv_dsl(self):
        dsl = parse_question("帮我查 2024年1月 注册用户的 LTV")

        self.assertEqual(dsl.scenario, "regist-user-ltv")
        self.assertEqual(dsl.start_day, "20240101")
        self.assertEqual(dsl.end_day, "20240131")

    def test_parse_question_asks_for_time_when_missing(self):
        with self.assertRaises(ClarificationNeeded) as ctx:
            parse_question("帮我查注册用户的 LTV")

        self.assertIn("时间范围", ctx.exception.question)

    def test_parse_question_asks_for_intent_when_ambiguous(self):
        with self.assertRaises(ClarificationNeeded) as ctx:
            parse_question("帮我看一下转化")

        self.assertIn("想看哪类转化", ctx.exception.question)

    def test_parse_cli_outputs_dsl_json(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "query_cli",
                "parse",
                "帮我查 2024年1月 注册用户的 LTV",
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        payload = json.loads(result.stdout)
        self.assertEqual(payload["scenario"], "regist-user-ltv")
        self.assertEqual(payload["time_range"]["start_day"], "20240101")

    def test_ask_cli_dry_run_prints_dsl_and_sql(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "query_cli",
                "ask",
                "帮我查 2024年1月 注册用户的 LTV",
                "--dry-run",
                "--limit",
                "100",
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        self.assertIn("DSL", result.stdout)
        self.assertIn("regist-user-ltv", result.stdout)
        self.assertIn("WITH regist_user AS", result.stdout)

    def test_write_env_sets_warehouse_credentials_file(self):
        with TemporaryDirectory() as tmp_dir:
            env_path = Path(tmp_dir) / "warehouse.env"

            write_env(
                env_path,
                {
                    "STARROCKS_USER": "user1",
                    "STARROCKS_PASSWORD": "pwd1",
                    "SPARKSQL_USERNAME": "user1",
                    "SPARKSQL_PASSWORD": "pwd1",
                },
            )

            loaded = load_env(env_path)
            self.assertEqual(loaded["STARROCKS_USER"], "user1")
            self.assertEqual(oct(env_path.stat().st_mode & 0o777), "0o600")

    def test_build_query_config_from_warehouse_env(self):
        config = build_query_config(
            {
                "STARROCKS_HOST": "sr",
                "STARROCKS_PORT": "9030",
                "STARROCKS_USER": "u",
                "STARROCKS_PASSWORD": "p",
                "STARROCKS_DATABASE": "hive.aws",
                "SPARKSQL_HOST": "spark",
                "SPARKSQL_PORT": "10010",
                "SPARKSQL_USERNAME": "u",
                "SPARKSQL_PASSWORD": "p",
            }
        )

        self.assertEqual(config["starrocks"]["host"], "sr")
        self.assertEqual(config["sparksql"]["db_port"], 10010)

    def test_create_run_artifacts_writes_sql_and_metadata(self):
        with TemporaryDirectory() as tmp_dir:
            artifacts = create_run_artifacts(
                sql="select 1",
                query="测试查询",
                output_dir=Path(tmp_dir) / "manual",
                execute=False,
            )

            self.assertTrue(Path(artifacts["sql_file"]).exists())
            self.assertTrue(Path(artifacts["metadata_file"]).exists())
            metadata = json.loads(Path(artifacts["metadata_file"]).read_text(encoding="utf-8"))
            self.assertEqual(metadata["query"], "测试查询")
            self.assertFalse(metadata["execute"])

    def test_run_query_records_starrocks_timeout_and_falls_back_to_spark(self):
        captured_sql = {}

        class TimeoutStarRocks:
            def __init__(self, config):
                self.config = config

        class FallbackSpark:
            def __init__(self, config):
                self.config = config

            def execute(self, sql):
                captured_sql["sql"] = sql
                return QueryResult(columns=["cnt"], rows=[{"cnt": 1}], engine="sparksql")

        def raise_timeout(engine, sql, timeout_seconds):
            raise QueryTimeout(f"StarRocks 查询超过 {timeout_seconds} 秒，准备切换引擎")

        config = {"starrocks": {}, "sparksql": {}}
        with patch("query_cli.runner.StarRocksEngine", TimeoutStarRocks), patch(
            "query_cli.runner.SparkSqlEngine", FallbackSpark
        ), patch("query_cli.runner.execute_with_timeout", raise_timeout):
            result = run_query("select 1", config, timeout_seconds=900)

        self.assertEqual(result.engine, "sparksql")
        self.assertTrue(captured_sql["sql"].startswith("-- Engine: Spark"))
        self.assertIn("StarRocks 查询超过 900 秒", "\n".join(result.notices))

    def test_doctor_cli_prints_status(self):
        with TemporaryDirectory() as tmp_dir:
            env = os.environ.copy()
            env["BI_QUERY_CONFIG_DIR"] = tmp_dir
            result = subprocess.run(
                [sys.executable, "-m", "query_cli", "doctor"],
                check=True,
                capture_output=True,
                text=True,
                env=env,
            )

            payload = json.loads(result.stdout)
            self.assertIn("checks", payload)
            self.assertIn("warehouse_env_exists", payload["checks"])

    def test_run_sql_dry_run_writes_artifacts(self):
        with TemporaryDirectory() as tmp_dir:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "query_cli",
                    "run-sql",
                    "--sql",
                    "select 1",
                    "--query",
                    "测试查询",
                    "--output-dir",
                    tmp_dir,
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            payload = json.loads(result.stdout)
            self.assertFalse(payload["execute"])
            self.assertTrue(Path(payload["sql_file"]).exists())


if __name__ == "__main__":
    unittest.main()
