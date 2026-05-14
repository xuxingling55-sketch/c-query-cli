from __future__ import annotations

import re


def validate_sql(sql: str) -> None:
    upper_sql = sql.upper()
    if "${" in sql:
        raise ValueError("SQL 仍包含未替换的参数占位符")
    if not re.search(r"\bLIMIT\s+\d+\b", upper_sql):
        raise ValueError("SQL 必须包含 LIMIT")
    if not (
        re.search(r"\bDAY\s+BETWEEN\b", upper_sql)
        or re.search(r"\bPAID_TIME_SK\s+BETWEEN\b", upper_sql)
        or re.search(r"\bPAID_TIME_SK\s*>=", upper_sql)
    ):
        raise ValueError("SQL 必须包含明确的时间或分区过滤")
    if " JOIN " in upper_sql and " ON " not in upper_sql:
        raise ValueError("SQL 使用 JOIN 时必须显式 ON 条件")
