from __future__ import annotations

import calendar
import re
from dataclasses import dataclass

from query_cli.dsl import QueryDSL


class ClarificationNeeded(ValueError):
    def __init__(self, question: str):
        super().__init__(question)
        self.question = question


@dataclass(frozen=True)
class IntentRule:
    scenario: str
    required_keywords: tuple[str, ...]
    any_keywords: tuple[str, ...] = ()
    blocked_keywords: tuple[str, ...] = ()
    granularity: str = "day"


INTENT_RULES: tuple[IntentRule, ...] = (
    IntentRule("regist-user-ltv", ("ltv",), ("注册", "新增"), granularity="cohort"),
    IntentRule("active-user-conversion-day", ("活跃", "转化"), granularity="day"),
    IntentRule("channel-order-conversion", ("渠道",), ("订单转化", "转化", "付费"), granularity="month"),
    IntentRule("channel-active-retention", ("渠道",), ("活跃留存", "留存", "活跃"), granularity="month"),
    IntentRule("company-gmv-month", ("gmv",), ("全公司", "营收"), granularity="month"),
    IntentRule("order-product-gmv", ("商品",), ("gmv", "营收"), granularity="month"),
    IntentRule("order-user-detail", ("订单", "明细"), granularity="detail"),
    IntentRule("active-pay-status-distribution", ("活跃", "分层"), granularity="day"),
    IntentRule("c-active-day", ("c端", "活跃"), granularity="day"),
    IntentRule("regist-channel-users", ("注册", "渠道"), ("明细", "标签"), granularity="detail"),
    IntentRule("regist-user-count-day", ("注册",), ("人数", "用户数", "新增"), granularity="day"),
)


def parse_question(question: str) -> QueryDSL:
    normalized = _normalize(question)
    scenario, granularity = _parse_intent(normalized)
    time_range = _parse_time_range(normalized)
    return QueryDSL(
        question=question,
        scenario=scenario,
        start_day=time_range[0],
        end_day=time_range[1],
        granularity=granularity,
        intent_confidence="rule",
    )


def _normalize(question: str) -> str:
    return (
        question.lower()
        .replace(" ", "")
        .replace("Ｃ", "c")
        .replace("端", "端")
    )


def _parse_time_range(text: str) -> tuple[str, str]:
    day_range = re.search(r"(\d{8})[~至到-]+(\d{8})", text)
    if day_range:
        return day_range.group(1), day_range.group(2)

    month_range = re.search(r"(\d{4})年?(\d{1,2})月[~至到-]+(\d{4})年?(\d{1,2})月", text)
    if month_range:
        start_year = int(month_range.group(1))
        start_month = int(month_range.group(2))
        end_year = int(month_range.group(3))
        end_month = int(month_range.group(4))
        return _month_start(start_year, start_month), _month_end(end_year, end_month)

    month = re.search(r"(\d{4})年?(\d{1,2})月", text)
    if month:
        year = int(month.group(1))
        month_num = int(month.group(2))
        return _month_start(year, month_num), _month_end(year, month_num)

    iso_month = re.search(r"(\d{4})-(\d{1,2})", text)
    if iso_month:
        year = int(iso_month.group(1))
        month_num = int(iso_month.group(2))
        return _month_start(year, month_num), _month_end(year, month_num)

    single_day = re.search(r"(\d{8})", text)
    if single_day:
        day = single_day.group(1)
        return day, day

    raise ClarificationNeeded("请补充时间范围，例如：2024年1月、20240101-20240131，或明确 start_day/end_day。")


def _month_start(year: int, month: int) -> str:
    _validate_month(month)
    return f"{year:04d}{month:02d}01"


def _month_end(year: int, month: int) -> str:
    _validate_month(month)
    last_day = calendar.monthrange(year, month)[1]
    return f"{year:04d}{month:02d}{last_day:02d}"


def _validate_month(month: int) -> None:
    if month < 1 or month > 12:
        raise ClarificationNeeded("月份不合法，请使用 1-12 月。")


def _parse_intent(text: str) -> tuple[str, str]:
    if _is_ambiguous_conversion(text):
        raise ClarificationNeeded(
            "你想看哪类转化？可选：注册渠道订单转化、活跃用户转化、注册转化月维度。"
        )

    matches: list[IntentRule] = []
    for rule in INTENT_RULES:
        if any(keyword in text for keyword in rule.blocked_keywords):
            continue
        if not all(keyword in text for keyword in rule.required_keywords):
            continue
        if rule.any_keywords and not any(keyword in text for keyword in rule.any_keywords):
            continue
        matches.append(rule)

    if not matches:
        raise ClarificationNeeded(
            "没理解你想查的业务问题。请说明是注册用户 LTV、活跃用户转化、渠道订单转化、渠道活跃留存、订单明细、商品 GMV 还是全公司 GMV。"
        )

    best = matches[0]
    return best.scenario, best.granularity


def _is_ambiguous_conversion(text: str) -> bool:
    return "转化" in text and not any(
        keyword in text for keyword in ("注册", "渠道", "活跃", "订单", "ltv")
    )
