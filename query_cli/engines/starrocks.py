from __future__ import annotations

from query_cli.engines import QueryResult


class StarRocksEngine:
    name = "StarRocks"

    def __init__(self, config: dict[str, object]):
        self.config = config

    def execute(self, sql: str) -> QueryResult:
        try:
            import pymysql
            from pymysql.cursors import DictCursor
        except ImportError as exc:
            raise RuntimeError(
                "缺少 pymysql 依赖。请先安装 requirements.txt 后再执行 StarRocks 查询。"
            ) from exc

        connection = pymysql.connect(
            host=str(self.config["host"]),
            port=int(self.config["port"]),
            user=str(self.config["user"]),
            password=str(self.config["password"]),
            database=str(self.config.get("database", "")),
            charset="utf8mb4",
            cursorclass=DictCursor,
        )
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql)
                rows = list(cursor.fetchall())
                columns = [desc[0] for desc in cursor.description or []]
            return QueryResult(columns=columns, rows=rows, engine=self.name)
        finally:
            connection.close()
