# C端 query_cli 知识库建设规范

> 本规范用于约束 `c-query-cli` 项目的知识沉淀方式。可执行代码保留在 Python 包中，业务知识按 `.cursor/knowledge` 分层维护。

## 核心原则

- **单一事实源**：可执行 SQL 不复制多份，统一引用 `query_cli/scenarios/*.sql`。
- **口径先行**：新增场景前先明确指标定义、表来源、时间范围、粒度、去重逻辑和输出字段。
- **结构化优先**：优先使用表格、清单、代码路径和命令，减少松散描述。
- **规则可执行**：文档中的 SQL 约束必须能映射到 `query_cli/sql_validator.py` 或测试用例。

## 信息归属

| 信息类型 | 放置位置 |
|---|---|
| 业务同事常用术语、易混概念 | `business-terms.md` |
| 指标定义、计算方式、表来源 | `glossary/【C端取数】_query_cli.md` |
| 表粒度、字段 COMMENT、枚举值、常用筛选条件 | `【C端取数】/ddl/*.sql` |
| 表和表之间的 JOIN 关系 | `table-relations.md` |
| 场景模板索引 | `sql-patterns.md` |
| 自然语言取数流程、澄清机制、执行链路 | `business-context/【C端取数】_query_cli.md` |
| SQL 书写与引擎切换规范 | `.cursor/rules/sql-standards.mdc`、`docs/sql-engine-standards.md` |
| 可执行 SQL 模板 | `query_cli/scenarios/*.sql` |
| 场景元数据 | `query_cli/scenarios/__init__.py` |

## 新增场景流程

1. 在 `query_cli/scenarios/` 新增 SQL 模板，参数使用 `${start_day}`、`${end_day}`、`${limit}`。
2. 在 `query_cli/scenarios/__init__.py` 登记场景名称、标题、指标、维度和校验说明。
3. 在 `tests/test_query_cli.py` 覆盖 SQL 渲染和规范校验。
4. 如新增依赖表，把完整 DDL 放入 `【C端取数】/ddl/` 并更新 `【C端取数】/ddl/README.md`。
5. 如新增指标或表关系，同步更新 `glossary/` 或 `table-relations.md`。
6. 运行 `python3 -m unittest tests/test_query_cli.py`。

## SQL 基础要求

- 必须包含明确时间或分区过滤。
- 必须显式写明 `JOIN` 类型和 `ON` 条件。
- 必须包含 `LIMIT`，且不超过 `10000`。
- 订单量使用 `COUNT(DISTINCT order_id)`。
- `aws.business_active_user_last_14_day` 只代表 C 端/私域活跃。
