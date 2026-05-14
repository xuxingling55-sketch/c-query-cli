from __future__ import annotations

from query_cli.engines import QueryResult


class SparkSqlEngine:
    name = "SparkSQL"

    def __init__(self, config: dict[str, object]):
        self.config = config

    def execute(self, sql: str) -> QueryResult:
        try:
            from pyhive import hive
        except ImportError as exc:
            raise RuntimeError(
                "缺少 pyhive 依赖。请先安装 requirements.txt 后再执行 SparkSQL 查询。"
            ) from exc

        connection = hive.Connection(
            host=str(self.config["db_host"]),
            port=int(self.config["db_port"]),
            username=str(self.config["username"]),
            password=str(self.config["password"]),
        )
        try:
            cursor = connection.cursor()
            cursor.execute(sql)
            rows_raw = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description or []]
            rows = [dict(zip(columns, row, strict=False)) for row in rows_raw]
            return QueryResult(columns=columns, rows=rows, engine=self.name)
        finally:
            connection.close()
