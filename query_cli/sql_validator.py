from __future__ import annotations

import re


def validate_sql(sql: str) -> None:
    upper_sql = sql.upper()
    if "${" in sql:
        raise ValueError("SQL 仍包含未替换的参数占位符")
    limit_match = re.search(r"\bLIMIT\s+(\d+)\b", upper_sql)
    if not limit_match:
        raise ValueError("SQL 必须包含 LIMIT")
    if int(limit_match.group(1)) > 10000:
        raise ValueError("LIMIT 不能超过 10000")

    partition_filter_re = re.compile(
        r"\b(DT|P_DATE|PT|DAY|PAID_TIME_SK)\b\s*(BETWEEN|=|>=|<=|>|<|IN\b)"
    )
    if not partition_filter_re.search(upper_sql):
        raise ValueError("SQL 必须包含明确的时间或分区过滤")
    if " JOIN " in upper_sql and " ON " not in upper_sql:
        raise ValueError("SQL 使用 JOIN 时必须显式 ON 条件")
