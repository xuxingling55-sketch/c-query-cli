from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Scenario:
    name: str
    title: str
    template_file: str
    summary: str
    metrics: tuple[str, ...]
    dimensions: tuple[str, ...]
    validation: str
    required_params: tuple[str, ...] = ("start_day", "end_day")

    @property
    def template_path(self) -> Path:
        return Path(__file__).with_name(self.template_file)


_SCENARIOS: dict[str, Scenario] = {
    "regist-user-count-day": Scenario(
        name="regist-user-count-day",
        title="新增注册用户日维度",
        template_file="regist_user_count_day.sql",
        summary="按注册日期、端口、注册渠道、学段统计新增注册用户数。",
        metrics=("regist_user_cnt",),
        dimensions=("regist_day", "os", "channel", "stage"),
        validation="注册用户数与 aws.user_increase_new_add_day 在同一 day 范围、u_from 和 user_sk>0 条件下对齐。",
    ),
    "regist-channel-users": Scenario(
        name="regist-channel-users",
        title="注册渠道标签用户明细",
        template_file="regist_channel_users.sql",
        summary="查询注册用户的一级、二级、三级渠道标签，可用于业务方下钻用户清单。",
        metrics=("u_user",),
        dimensions=(
            "regist_day",
            "regist_timestamp",
            "os",
            "regist_channel_label1",
            "regist_channel_label2",
            "regist_channel_label3",
        ),
        validation="渠道标签来自 aws.user_increase_channel_label_day，注册基础信息来自 aws.user_increase_new_add_day。",
    ),
    "regist-user-ltv": Scenario(
        name="regist-user-ltv",
        title="注册用户 LTV",
        template_file="regist_user_ltv.sql",
        summary="按注册 cohort 统计注册用户在所选时间窗口内的到账金额 LTV、付费用户和订单数。",
        metrics=("regist_user_cnt", "pay_user_cnt", "order_cnt", "ltv_amount", "avg_ltv_amount"),
        dimensions=("regist_day", "regist_month", "os", "regist_channel_label1", "regist_channel_label2"),
        validation="LTV 金额使用 dws.topic_order_detail.arrival_amount，订单状态取 支付成功/退款成功，订单按 order_id 去重。",
    ),
    "regist-channel-conversion-month": Scenario(
        name="regist-channel-conversion-month",
        title="注册转化月维度",
        template_file="regist_channel_conversion_month.sql",
        summary=(
            "按注册月、端、注册渠道标签统计注册用户、当月付费、当月支付金额、次月留存，"
            "并补充去年同期 FULL_MONTH、MTD 和 MIX 口径。"
        ),
        metrics=(
            "install_users",
            "pay_user_num",
            "pay_amount",
            "retention_users",
            "ly_install_users",
            "ly_pay_user_num",
            "ly_pay_amount",
            "ly_retention_users",
        ),
        dimensions=(
            "report_type",
            "report_month",
            "os",
            "regist_channel_label1",
            "regist_channel_label2",
        ),
        validation=(
            "注册用户数可与 aws.user_increase_new_add_day 在同一 start_day/end_day、端口和 user_sk>0 条件下对齐；"
            "付费金额来自订单到账金额，留存使用次月 C 端活跃。"
        ),
    ),
    "channel-active-retention": Scenario(
        name="channel-active-retention",
        title="注册渠道活跃留存",
        template_file="channel_active_retention.sql",
        summary="按注册渠道统计注册用户在后续活跃窗口内的活跃留存人数和留存率。",
        metrics=("regist_user_cnt", "active_user_cnt", "active_retention_rate"),
        dimensions=("regist_month", "active_month", "os", "regist_channel_label1", "regist_channel_label2"),
        validation="活跃数据使用 aws.business_active_user_last_14_day，该表仅覆盖 C 端/私域活跃。",
    ),
    "c-active-day": Scenario(
        name="c-active-day",
        title="C 端活跃日维度",
        template_file="c_active_day.sql",
        summary=(
            "按日统计 C 端活跃用户、当日付费用户、订单量、支付金额，并关联去年同期。"
            "活跃底表先聚合到一人一天一行，避免 DISTINCT 膨胀。"
        ),
        metrics=(
            "active_cnt",
            "pay_user_cnt",
            "order_cnt",
            "pay_amount",
            "active_cnt_ly",
            "pay_user_cnt_ly",
            "order_cnt_ly",
            "pay_amount_ly",
        ),
        dimensions=(
            "stat_date",
            "business_user_pay_status_business",
            "business_user_pay_status_statistics",
            "mid_active_type",
        ),
        validation=(
            "活跃人数可与 dws.topic_user_active_detail_day 在 client_os、product_id、active_user_attribution、"
            "is_test_user 条件下按 day 去重对齐；订单指标来自 dws.topic_order_detail 的正价订单。"
        ),
    ),
    "active-user-conversion-day": Scenario(
        name="active-user-conversion-day",
        title="活跃用户转化日维度",
        template_file="active_user_conversion_day.sql",
        summary="按活跃日、商业化付费分层和 GMV 归属统计 C 端活跃用户转化、订单和正价营收。",
        metrics=("active_user_cnt", "pay_user_cnt", "order_cnt", "normal_price_amount", "conversion_rate"),
        dimensions=("day", "business_user_pay_status_business_day", "business_gmv_attribution"),
        validation="活跃人数对 aws.business_active_user_last_14_day 去重；付费人数用 pay_user_sk 去重，不能对标记字段求和。",
    ),
    "active-pay-status-distribution": Scenario(
        name="active-pay-status-distribution",
        title="活跃用户付费分层分布",
        template_file="active_pay_status_distribution.sql",
        summary="按日/月/年商业化付费分层统计 C 端活跃用户分布。",
        metrics=("active_user_cnt",),
        dimensions=(
            "day",
            "business_user_pay_status_business_day",
            "business_user_pay_status_business_month",
            "business_user_pay_status_business_year",
        ),
        validation="仅使用 business_user_pay_status_* 字段，避免已废弃电销字段。",
    ),
    "company-gmv-month": Scenario(
        name="company-gmv-month",
        title="全公司 GMV 月维度",
        template_file="company_gmv_month.sql",
        summary=(
            "按月、商品业务类目、商品标签、GMV 归属和订单状态统计全公司正价 GMV、订单数、付费用户数，"
            "并输出去年同期 FULL_MONTH、MTD 和 MIX 口径。"
        ),
        metrics=(
            "total_order_amount",
            "order_cnt",
            "pay_user_cnt",
            "total_order_amount_ly",
            "order_cnt_ly",
            "pay_user_cnt_ly",
        ),
        dimensions=(
            "report_type",
            "stat_date",
            "business_good_kind_name_level_1",
            "product_tag",
            "business_gmv_attribution",
            "status",
        ),
        validation=(
            "订单量使用 count(distinct order_id)，付费用户使用 count(distinct u_user)，"
            "金额按子订单粒度 sum(sub_amount)，筛选 original_amount>=39 且 business_gmv_attribution 非空。"
        ),
    ),
    "order-user-detail": Scenario(
        name="order-user-detail",
        title="订单用户明细",
        template_file="order_user_detail.sql",
        summary="查询全域订单用户明细，包含订单、用户、商品、金额、业务归属和付费分层。",
        metrics=("order_id", "u_user", "order_amount", "sub_amount", "arrival_amount"),
        dimensions=("paid_time_sk", "status", "business_gmv_attribution", "good_kind_name_level_2"),
        validation="dws.topic_order_detail 是子订单粒度；如统计订单量需在明细外层 count(distinct order_id)。",
    ),
    "order-product-gmv": Scenario(
        name="order-product-gmv",
        title="商品类目 GMV",
        template_file="order_product_gmv.sql",
        summary="按商品 2.0 类目、策略组商品类目和 GMV 归属统计订单金额、订单量、付费用户。",
        metrics=("sub_amount", "order_cnt", "pay_user_cnt"),
        dimensions=(
            "good_kind_name_level_1",
            "good_kind_name_level_2",
            "business_good_kind_name_level_1",
            "business_gmv_attribution",
        ),
        validation="商品 2.0 类目 good_kind_* 与策略组类目 business_good_kind_* 不可混用。",
    ),
    "channel-order-conversion": Scenario(
        name="channel-order-conversion",
        title="注册渠道订单转化",
        template_file="channel_order_conversion.sql",
        summary="按注册渠道统计注册用户后续订单转化、正价订单数和到账金额。",
        metrics=("regist_user_cnt", "pay_user_cnt", "order_cnt", "arrival_amount", "conversion_rate"),
        dimensions=("regist_month", "os", "regist_channel_label1", "regist_channel_label2"),
        validation="注册用户来自渠道标签链路；订单转化来自 dws.topic_order_detail，并按 order_id 去重。",
    ),
}


def list_scenarios() -> tuple[str, ...]:
    return tuple(sorted(_SCENARIOS))


def get_scenario(name: str) -> Scenario:
    try:
        return _SCENARIOS[name]
    except KeyError as exc:
        choices = ", ".join(list_scenarios())
        raise ValueError(f"未知场景：{name}。可选场景：{choices}") from exc
