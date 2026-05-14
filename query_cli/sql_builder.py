from __future__ import annotations

import re
from string import Template

from query_cli.scenarios import Scenario
from query_cli.sql_validator import validate_sql


DAY_RE = re.compile(r"^\d{8}$")


def _validate_day(name: str, value: str) -> None:
    if not DAY_RE.match(value):
        raise ValueError(f"{name} 必须是 yyyymmdd 格式，例如 20240131")


def build_sql(scenario: Scenario, params: dict[str, str]) -> str:
    missing = [name for name in scenario.required_params if not params.get(name)]
    if missing:
        raise ValueError(
            "缺少时间范围。请补充 --start-day 和 --end-day 后再执行。"
        )

    start_day = str(params["start_day"])
    end_day = str(params["end_day"])
    _validate_day("start_day", start_day)
    _validate_day("end_day", end_day)
    if start_day > end_day:
        raise ValueError("start_day 不能晚于 end_day")

    limit = str(params.get("limit") or "10000")
    if not limit.isdigit() or int(limit) <= 0:
        raise ValueError("limit 必须是正整数")

    template = Template(scenario.template_path.read_text(encoding="utf-8"))
    sql = template.safe_substitute(
        start_day=start_day,
        end_day=end_day,
        limit=limit,
    )
    validate_sql(sql)
    return sql


def render_sql_report(scenario: Scenario, sql: str) -> str:
    metrics = "\n".join(f"- `{metric}`" for metric in scenario.metrics)
    dimensions = "\n".join(f"- `{dimension}`" for dimension in scenario.dimensions)
    return (
        f"# {scenario.title}\n\n"
        "## 思路摘要\n"
        f"{scenario.summary}\n\n"
        "## 可执行 SQL\n"
        "```sql\n"
        f"{sql.rstrip()}\n"
        "```\n\n"
        "## 输出维度\n"
        f"{dimensions}\n\n"
        "## 输出指标\n"
        f"{metrics}\n\n"
        "## 口径说明与校验方法\n"
        f"{scenario.validation}\n"
    )
