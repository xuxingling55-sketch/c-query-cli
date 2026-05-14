# C端取数 DDL 索引

本目录保存 `c-query-cli` 当前 12 个内置场景实际依赖表的完整 DDL。复制来源为 `AI-Data-Retrieval-Workflow/.cursor/knowledge`。

| 表名 | 文件 | 原始来源 | 用途 |
|---|---|---|---|
| `aws.user_increase_new_add_day` | `aws.user_increase_new_add_day.sql` | `【投放】/ddl` | 新增注册用户、注册端口、注册日期 |
| `aws.user_increase_channel_label_day` | `aws.user_increase_channel_label_day.sql` | `【投放】/ddl` | 注册渠道一级、二级、三级标签 |
| `aws.business_active_user_last_14_day` | `aws.business_active_user_last_14_day.sql` | `【宽表】/ddl` | C 端/私域活跃、付费分层、转化辅助 |
| `dws.topic_order_detail` | `dws.topic_order_detail.sql` | `【宽表】/ddl` | 全公司订单、GMV、商品类目、业务归属 |
| `dws.topic_user_active_detail_day` | `dws.topic_user_active_detail_day.sql` | `【宽表】/ddl` | C 端活跃日维度场景的活跃底表 |
| `dw.fact_order_detail` | `dw.fact_order_detail.sql` | `【宽表】/ddl` | 注册转化月维度中的订单事实表 |

## 维护规则

- DDL 文件用于字段查询和口径追溯，不直接参与 Python 打包。
- 新增场景依赖新表时，必须把对应 DDL 放入本目录并更新本索引。
- 如 DDL 与源知识库不一致，以源知识库最新 DDL 为准，并同步复制到本目录。
- 不要在 DDL 或索引中写入任何真实账号、密码或 token。
