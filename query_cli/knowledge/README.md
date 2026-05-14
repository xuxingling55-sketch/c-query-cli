# C端 query_cli 知识包

本目录用于随 CLI 一起交付业务方可读的取数知识。CLI 第一版围绕注册、渠道、活跃、订单、LTV、转化等分析能力内置多个场景，依赖以下核心表：

| 表名 | 用途 | 原始知识来源 |
|---|---|---|
| `aws.user_increase_new_add_day` | 新增注册用户、注册端口、注册渠道 | `.cursor/knowledge/【投放】/ddl/aws.user_increase_new_add_day.sql` |
| `aws.user_increase_channel_label_day` | 注册渠道一级/二级/三级标签 | `.cursor/knowledge/【投放】/ddl/aws.user_increase_channel_label_day.sql` |
| `aws.business_active_user_last_14_day` | C 端/私域商业化活跃、付费分层、留存辅助 | `.cursor/knowledge/【宽表】/ddl/aws.business_active_user_last_14_day.sql` |
| `dws.topic_order_detail` | 全公司订单、GMV、商品类目、业务归属 | `.cursor/knowledge/【宽表】/ddl/dws.topic_order_detail.sql` |

## 关键口径

- 日期范围由业务方传入；缺少时间范围时不生成、不执行 SQL。
- 自然语言提问链路为：业务问题 -> DSL -> SQL -> 查询结果；意图或时间不清楚时先澄清。
- `aws.business_active_user_last_14_day` 只包含 C 端，即私域活跃数据。
- `dws.topic_order_detail` 是子订单粒度，订单量必须使用 `count(distinct order_id)`。
- 正价订单优先使用 `original_amount >= 39` 或场景 SQL 中明确的正价条件。
- 业务 GMV 归属统一使用 `business_gmv_attribution`。
- SQL 默认追加 `LIMIT 10000`；`--limit` 只能调小或用于采样，不能超过 `10000`。
- SQL 必须包含明确的时间或分区过滤，支持 `dt`、`p_date`、`pt`、`day`、`paid_time_sk` 等字段。
- SQL 使用 `JOIN` 时必须显式写明 `JOIN` 类型和 `ON` 条件。
- 真实查库优先使用 `StarRocks`；超过 15 分钟后记录原因并切换到 `SparkSQL`。

## 场景与表依赖

| 能力分类 | 场景 | 表依赖 |
|---|---|---|
| 注册 | `regist-user-count-day` | `aws.user_increase_new_add_day` |
| 注册 | `regist-channel-users` | `aws.user_increase_new_add_day`、`aws.user_increase_channel_label_day` |
| 注册 + LTV | `regist-user-ltv` | `aws.user_increase_new_add_day`、`aws.user_increase_channel_label_day`、`dws.topic_order_detail` |
| 注册 + 转化 | `regist-channel-conversion-month` | `aws.user_increase_new_add_day`、`aws.user_increase_channel_label_day`、`dw.fact_order_detail`、`aws.business_active_user_last_14_day` |
| 渠道 + 活跃 | `channel-active-retention` | `aws.user_increase_new_add_day`、`aws.user_increase_channel_label_day`、`aws.business_active_user_last_14_day` |
| 渠道 + 订单 | `channel-order-conversion` | `aws.user_increase_new_add_day`、`aws.user_increase_channel_label_day`、`dws.topic_order_detail` |
| 活跃 | `c-active-day` | `dws.topic_user_active_detail_day`、`dws.topic_order_detail` |
| 活跃 + 转化 | `active-user-conversion-day` | `aws.business_active_user_last_14_day` |
| 活跃分层 | `active-pay-status-distribution` | `aws.business_active_user_last_14_day` |
| 订单 | `order-user-detail` | `dws.topic_order_detail` |
| 商品 GMV | `order-product-gmv` | `dws.topic_order_detail` |
| 全公司 GMV | `company-gmv-month` | `dws.topic_order_detail` |

完整 DDL 以仓库知识库中的 DDL 文件为准；CLI 场景 SQL 位于 `query_cli/scenarios/`。

完整 SQL 与查询引擎规范见 `docs/sql-engine-standards.md`。

## 自然语言使用示例

```bash
c-query-cli doctor

c-query-cli setup-warehouse

c-query-cli parse "帮我查 2024年1月 注册用户的 LTV"

c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" --dry-run

c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" \
  --output outputs/regist_ltv.csv
```

如果业务问题缺少时间，CLI 会提示补充时间范围；如果只说“转化”这类不明确问题，CLI 会要求确认具体要看注册渠道订单转化、活跃用户转化还是注册转化月维度。

## 运行产物

`run-sql` 默认是 dry-run，会创建一次运行目录：

```bash
c-query-cli run-sql --sql "select 1" --query "测试查询"
```

输出目录形如：

```text
c-query-cli-runs/YYYYMMDD-HHMMSS-测试查询/
├── query.sql
├── metadata.json
└── result.csv
```
