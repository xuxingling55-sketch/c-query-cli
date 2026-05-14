# C端 query_cli 标准 SQL 参考库

可执行模板统一位于 `query_cli/scenarios/`。本文件只做索引和口径提示，不复制 SQL 全文。

| 能力分类 | 场景名 | 模板文件 | 说明 |
|---|---|---|---|
| 注册 | `regist-user-count-day` | `query_cli/scenarios/regist_user_count_day.sql` | 新增注册用户日维度 |
| 注册 | `regist-channel-users` | `query_cli/scenarios/regist_channel_users.sql` | 注册渠道标签用户明细 |
| 注册 + LTV | `regist-user-ltv` | `query_cli/scenarios/regist_user_ltv.sql` | 注册用户 LTV |
| 注册 + 转化 | `regist-channel-conversion-month` | `query_cli/scenarios/regist_channel_conversion_month.sql` | 注册转化月维度 |
| 渠道 + 活跃 | `channel-active-retention` | `query_cli/scenarios/channel_active_retention.sql` | 注册渠道活跃留存 |
| 渠道 + 订单 | `channel-order-conversion` | `query_cli/scenarios/channel_order_conversion.sql` | 注册渠道订单转化 |
| 活跃 | `c-active-day` | `query_cli/scenarios/c_active_day.sql` | C 端活跃日维度 |
| 活跃 + 转化 | `active-user-conversion-day` | `query_cli/scenarios/active_user_conversion_day.sql` | 活跃用户转化日维度 |
| 活跃分层 | `active-pay-status-distribution` | `query_cli/scenarios/active_pay_status_distribution.sql` | 活跃用户付费分层分布 |
| 订单 | `order-user-detail` | `query_cli/scenarios/order_user_detail.sql` | 订单用户明细 |
| 商品 GMV | `order-product-gmv` | `query_cli/scenarios/order_product_gmv.sql` | 商品类目 GMV |
| 全公司 GMV | `company-gmv-month` | `query_cli/scenarios/company_gmv_month.sql` | 全公司 GMV 月维度 |

## 使用方式

```bash
c-query-cli show-sql regist-user-ltv \
  --start-day 20240101 \
  --end-day 20240131 \
  --limit 10000
```

自然语言入口：

```bash
c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" --dry-run
```

## 模板约束

- 日期参数使用 `${start_day}`、`${end_day}`。
- 返回行数参数使用 `${limit}`。
- 模板必须通过 `query_cli/sql_validator.py` 校验。
- 新增或修改模板后必须运行 `python3 -m unittest tests/test_query_cli.py`。
