# C端 query_cli 场景模板索引

本目录用于对齐 `AI-Data-Retrieval-Workflow` 的 `code/sql` 结构。为了避免 SQL 模板出现多份事实源，真实可执行模板不复制到这里，统一保留在：

```text
query_cli/scenarios/
```

## 模板入口

| 场景名 | 可执行模板 |
|---|---|
| `regist-user-count-day` | `query_cli/scenarios/regist_user_count_day.sql` |
| `regist-channel-users` | `query_cli/scenarios/regist_channel_users.sql` |
| `regist-user-ltv` | `query_cli/scenarios/regist_user_ltv.sql` |
| `regist-channel-conversion-month` | `query_cli/scenarios/regist_channel_conversion_month.sql` |
| `channel-active-retention` | `query_cli/scenarios/channel_active_retention.sql` |
| `channel-order-conversion` | `query_cli/scenarios/channel_order_conversion.sql` |
| `c-active-day` | `query_cli/scenarios/c_active_day.sql` |
| `active-user-conversion-day` | `query_cli/scenarios/active_user_conversion_day.sql` |
| `active-pay-status-distribution` | `query_cli/scenarios/active_pay_status_distribution.sql` |
| `order-user-detail` | `query_cli/scenarios/order_user_detail.sql` |
| `order-product-gmv` | `query_cli/scenarios/order_product_gmv.sql` |
| `company-gmv-month` | `query_cli/scenarios/company_gmv_month.sql` |

## 校验命令

```bash
python3 -m unittest tests/test_query_cli.py
```

## 生成 SQL

```bash
c-query-cli show-sql regist-user-ltv \
  --start-day 20240101 \
  --end-day 20240131 \
  --limit 10000
```
