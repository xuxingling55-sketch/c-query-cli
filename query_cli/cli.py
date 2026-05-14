from __future__ import annotations

import argparse
import getpass
import json
import sys
from pathlib import Path

from query_cli.config_loader import load_config
from query_cli.exporter import export_csv
from query_cli.intent_parser import ClarificationNeeded, parse_question
from query_cli.run_artifacts import create_run_artifacts
from query_cli.runner import run_query
from query_cli.scenarios import get_scenario, list_scenarios
from query_cli.sql_builder import build_sql, render_sql_report
from query_cli.warehouse_config import (
    WAREHOUSE_DEFAULTS,
    build_query_config,
    default_warehouse_env_path,
    load_env,
    write_env,
)


def _add_common_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--start-day", dest="start_day", help="开始日期，格式 yyyymmdd")
    parser.add_argument("--end-day", dest="end_day", help="结束日期，格式 yyyymmdd")
    parser.add_argument("--limit", default="10000", help="返回行数上限，默认 10000")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="c-query-cli",
        description="C端 query_cli：面向业务方的自然语言自动取数 CLI",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    show_sql = subparsers.add_parser("show-sql", help="只渲染场景 SQL，不执行")
    show_sql.add_argument("scenario", choices=list_scenarios())
    _add_common_args(show_sql)

    run = subparsers.add_parser("run", help="执行场景 SQL 并导出 CSV")
    run.add_argument("scenario", choices=list_scenarios())
    run.add_argument("--output", required=True, help="CSV 导出路径")
    run.add_argument("--config", help="本地 config.json 路径")
    run.add_argument("--timeout-seconds", type=int, default=900, help="StarRocks 超时秒数")
    _add_common_args(run)

    parse = subparsers.add_parser("parse", help="将自然语言问题解析为 DSL")
    parse.add_argument("question", help="业务方自然语言问题")

    ask = subparsers.add_parser("ask", help="自然语言提问：问题 -> DSL -> SQL -> 查询结果")
    ask.add_argument("question", help="业务方自然语言问题")
    ask.add_argument("--dry-run", action="store_true", help="只输出 DSL 和 SQL，不执行查询")
    ask.add_argument("--output", help="CSV 导出路径；执行查询时可选，默认写入 outputs/")
    ask.add_argument("--config", help="本地 config.json 路径")
    ask.add_argument("--timeout-seconds", type=int, default=900, help="StarRocks 超时秒数")
    ask.add_argument("--limit", default="10000", help="返回行数上限，默认 10000")

    subparsers.add_parser("doctor", help="检查本地配置、依赖和场景目录")

    setup_warehouse = subparsers.add_parser("setup-warehouse", help="写入本地数据库连接凭据")
    setup_warehouse.add_argument("--env", help="warehouse.env 路径，默认 ~/.config/c-query-cli/warehouse.env")

    run_sql = subparsers.add_parser("run-sql", help="渲染或执行任意 SQL，并生成运行产物")
    run_sql.add_argument("--file", help="SQL 文件路径")
    run_sql.add_argument("--sql", help="内联 SQL")
    run_sql.add_argument("--query", help="原始业务问题，写入 metadata")
    run_sql.add_argument("--output-dir", help="输出目录；默认 c-query-cli-runs/<timestamp>-<slug>/")
    run_sql.add_argument("--execute", action="store_true", help="实际执行 SQL；默认 dry-run")
    run_sql.add_argument("--config", help="兼容旧版 JSON config 路径")
    run_sql.add_argument("--env", help="warehouse.env 路径")
    run_sql.add_argument("--timeout-seconds", type=int, default=900, help="StarRocks 超时秒数")

    subparsers.add_parser("agent-rules", help="输出给 Agent 使用的规则")

    subparsers.add_parser("list", help="列出可用场景")
    return parser


def _params_from_args(args: argparse.Namespace) -> dict[str, str]:
    return {
        "start_day": args.start_day,
        "end_day": args.end_day,
        "limit": args.limit,
    }


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "list":
            for name in list_scenarios():
                scenario = get_scenario(name)
                print(f"{name}\t{scenario.title}")
            return 0

        if args.command == "doctor":
            print(json.dumps(_doctor_status(), ensure_ascii=False, indent=2))
            return 0

        if args.command == "setup-warehouse":
            env_path = Path(args.env).expanduser() if args.env else default_warehouse_env_path()
            same_user = input("StarRocks/SparkSQL 是否使用同一账号？[Y/n]: ").strip().lower()
            if same_user in ("", "y", "yes"):
                user = _prompt_required("数据库用户名")
                password = _prompt_required("数据库密码", secret=True)
                values = {
                    "STARROCKS_USER": user,
                    "STARROCKS_PASSWORD": password,
                    "SPARKSQL_USERNAME": user,
                    "SPARKSQL_PASSWORD": password,
                }
            else:
                values = {
                    "STARROCKS_USER": _prompt_required("StarRocks 用户名"),
                    "STARROCKS_PASSWORD": _prompt_required("StarRocks 密码", secret=True),
                    "SPARKSQL_USERNAME": _prompt_required("SparkSQL 用户名"),
                    "SPARKSQL_PASSWORD": _prompt_required("SparkSQL 密码", secret=True),
                }
            write_env(env_path, values)
            print(json.dumps({"warehouse_env_path": str(env_path)}, ensure_ascii=False, indent=2))
            return 0

        if args.command == "agent-rules":
            print(_agent_rules())
            return 0

        if args.command == "run-sql":
            sql = _read_sql_input(args.file, args.sql)
            artifacts = create_run_artifacts(sql, query=args.query, output_dir=args.output_dir, execute=args.execute)
            if not args.execute:
                print(json.dumps({**artifacts, "execute": False}, ensure_ascii=False, indent=2))
                return 0
            config = _load_query_config(args.config, args.env)
            result = run_query(sql, config, args.timeout_seconds)
            export_csv(Path(artifacts["result_file"]), result.columns, result.rows)
            print(json.dumps({**artifacts, "execute": True, "engine": result.engine}, ensure_ascii=False, indent=2))
            return 0

        if args.command == "parse":
            dsl = parse_question(args.question)
            print(json.dumps(dsl.to_dict(), ensure_ascii=False, indent=2))
            return 0

        if args.command == "ask":
            dsl = parse_question(args.question)
            scenario = get_scenario(dsl.scenario)
            sql = build_sql(scenario, dsl.to_sql_params(args.limit))
            print("## DSL")
            print(json.dumps(dsl.to_dict(), ensure_ascii=False, indent=2))
            print()
            print(render_sql_report(scenario, sql))
            if args.dry_run:
                return 0
            config = _load_query_config(args.config, None)
            result = run_query(sql, config, args.timeout_seconds)
            output = args.output or _default_output_path(dsl)
            output_path = export_csv(Path(output), result.columns, result.rows)
            print(f"\n查询完成。引擎：{result.engine}；导出：{output_path}")
            return 0

        scenario = get_scenario(args.scenario)
        sql = build_sql(scenario, _params_from_args(args))

        if args.command == "show-sql":
            print(render_sql_report(scenario, sql))
            return 0

        if args.command == "run":
            config = load_config(args.config)
            result = run_query(sql, config, args.timeout_seconds)
            output_path = export_csv(Path(args.output), result.columns, result.rows)
            print(f"查询完成。引擎：{result.engine}；导出：{output_path}")
            return 0

        parser.error(f"未知命令：{args.command}")
        return 2
    except ClarificationNeeded as exc:
        print(f"需要澄清：{exc.question}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 - CLI needs concise user-facing errors.
        print(f"错误：{exc}", file=sys.stderr)
        return 1


def _default_output_path(dsl) -> str:
    return f"outputs/{dsl.scenario}_{dsl.start_day}_{dsl.end_day}.csv"


def _read_sql_input(sql_file: str | None, sql_text: str | None) -> str:
    if sql_file:
        return Path(sql_file).expanduser().read_text(encoding="utf-8").strip().rstrip(";")
    if sql_text:
        return sql_text.strip().rstrip(";")
    raise ValueError("请通过 --file 或 --sql 提供 SQL")


def _load_query_config(config_path: str | None, env_path: str | None):
    if config_path:
        return load_config(config_path)
    path = Path(env_path).expanduser() if env_path else default_warehouse_env_path()
    if not path.exists():
        raise FileNotFoundError(f"数据库配置不存在：{path}。请先运行 setup-warehouse。")
    return build_query_config(load_env(path))


def _doctor_status() -> dict[str, object]:
    env_path = default_warehouse_env_path()
    return {
        "ok": env_path.exists(),
        "checks": {
            "warehouse_env_exists": env_path.exists(),
            "scenario_count": len(list_scenarios()),
        },
        "details": {
            "warehouse_env_path": str(env_path),
            "default_connection": WAREHOUSE_DEFAULTS,
        },
    }


def _prompt_required(label: str, secret: bool = False) -> str:
    while True:
        value = getpass.getpass(f"{label}: ") if secret else input(f"{label}: ")
        value = value.strip()
        if value:
            return value
        print(f"{label} 不能为空。")


def _agent_rules() -> str:
    return """当用户提出注册、渠道、活跃、订单、LTV、GMV、转化相关取数问题时：
1. 先调用 `c-query-cli ask "<用户原问题>" --dry-run`，让 C端 query_cli 生成 DSL 与 SQL。
2. 如果 CLI 返回“需要澄清”，先向用户确认时间范围或具体转化类型，不要直接编造 SQL。
3. 用户确认后再调用 `c-query-cli ask "<用户原问题>" --config <warehouse.env或config.json> --output <csv>` 执行。
4. 日期是强制条件；用户没说时间时必须反问。
5. `aws.business_active_user_last_14_day` 只代表 C 端/私域活跃，不要解释成全公司活跃。
6. 订单量使用 `count(distinct order_id)`，不要用 `count(*)` 当订单量。
7. 执行 SQL 前必须告知用户输出目录或 CSV 路径。"""
