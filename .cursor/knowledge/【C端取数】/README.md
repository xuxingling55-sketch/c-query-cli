# C端取数知识目录

本目录存放 `c-query-cli` 当前可查场景依赖的完整 DDL。业务术语和指标口径在上层知识库维护：

- 业务术语：`../business-terms.md`
- 业务知识字典：`../glossary/【C端取数】_query_cli.md`
- 表关系：`../table-relations.md`
- 场景 SQL 索引：`../sql-patterns.md`

## DDL 目录

```text
ddl/
├── aws.business_active_user_last_14_day.sql
├── aws.user_increase_channel_label_day.sql
├── aws.user_increase_new_add_day.sql
├── dw.fact_order_detail.sql
├── dws.topic_order_detail.sql
└── dws.topic_user_active_detail_day.sql
```

这些 DDL 用于让 Agent 查询字段、枚举值、表粒度和常用筛选条件。可执行 SQL 模板仍以 `query_cli/scenarios/*.sql` 为准。
