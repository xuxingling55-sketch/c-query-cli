from __future__ import annotations

from query_cli.engines import QueryResult, QueryTimeout, execute_with_timeout
from query_cli.engines.sparksql import SparkSqlEngine
from query_cli.engines.starrocks import StarRocksEngine


def run_query(
    sql: str,
    config: dict[str, object],
    timeout_seconds: int = 900,
) -> QueryResult:
    starrocks = StarRocksEngine(config["starrocks"])  # type: ignore[arg-type]
    try:
        return execute_with_timeout(starrocks, sql, timeout_seconds)
    except QueryTimeout as exc:
        spark_sql = "-- Engine: Spark\n" + sql
        sparksql = SparkSqlEngine(config["sparksql"])  # type: ignore[arg-type]
        result = sparksql.execute(spark_sql)
        return QueryResult(
            columns=result.columns,
            rows=result.rows,
            engine=result.engine,
            notices=[
                str(exc),
                "已按查询引擎切换工作流从 StarRocks 切换到 SparkSQL。",
            ],
        )
