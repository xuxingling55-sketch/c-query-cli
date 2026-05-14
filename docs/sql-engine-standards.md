# C端 query_cli SQL 与查询引擎规范

本文档沉淀项目内置的 SQL 生成、校验和执行规则，来源于 `sql-standards.mdc` 与 `query-engine-workflow`。后续新增场景 SQL、Agent 提示词或飞书机器人接入都应遵守这里的规范。

## SQL 书写规范

生成或执行 SQL 前，必须先明确以下口径：

- 统计对象：使用哪些表和字段。
- 时间范围：必须来自用户输入，不能编造。
- 聚合粒度：按日、月、渠道、端口、商品类目或用户等维度。
- 去重逻辑：明确 `DISTINCT`、`GROUP BY` 或订单去重字段。
- 输出字段：明确维度字段和指标字段。

所有 SQL 必须满足：

- 必须包含明确的时间或分区过滤，支持 `dt`、`p_date`、`pt`、`day`、`paid_time_sk` 等字段。
- 必须限制时间范围，禁止全表扫描。
- 使用 `JOIN` 时必须写明 `INNER JOIN`、`LEFT JOIN` 等类型，并提供 `ON` 条件。
- 模板中使用 `${start_day}`、`${end_day}`、`${limit}` 等占位符，不在模板里硬编码业务查询日期。
- 对可能为空的字段使用 `IFNULL`、`COALESCE` 或业务认可的空值处理方式。
- 所有 SQL 必须带 `LIMIT`，默认 `LIMIT 10000`，且 `LIMIT` 不允许超过 `10000`。
- 日期与时间字段需保持同一口径；跨时区场景必须显式说明转换方式。

## 输出格式

`show-sql` 和 `ask --dry-run` 输出必须包含：

1. `思路摘要`：说明业务目的和关键逻辑。
2. `可执行 SQL`：完整 SQL 代码块。
3. `输出维度` 与 `输出指标`：列出结果字段。
4. `口径说明与校验方法`：说明字段定义、去重方式和可校验点。

## 查询引擎工作流

真实查库时统一采用双引擎策略：

1. 优先使用 `StarRocks` 执行 SQL。
2. `StarRocks` 超过 `900` 秒，即 15 分钟，视为超时。
3. 超时后记录切换原因，并在 fallback SQL 前追加 `-- Engine: Spark`。
4. 切换到 `SparkSQL` 重新执行。
5. 返回结果时保留最终使用的 `engine`，并在 `notices` 中记录超时与切换说明。

## 配置与安全

- 真实数据库账号密码只能保存在本机 `~/.config/c-query-cli/warehouse.env`。
- `warehouse.env` 由 `c-query-cli setup-warehouse` 交互式生成，文件权限为 `0600`。
- 不允许把真实账号、密码、token 写入 Git、文档、SQL、metadata 或聊天记录。
- 仓库内只保留 `query_cli/config.template.json` 这类占位符模板。

## 维护要求

新增场景时至少完成：

- 在 `query_cli/scenarios/` 新增 SQL 模板。
- 在 `query_cli/scenarios/__init__.py` 登记场景、指标、维度和校验说明。
- 确保模板通过 `validate_sql()` 校验。
- 补充或更新 `tests/test_query_cli.py`，覆盖 SQL 渲染、校验和自然语言解析。
- 运行 `python3 -m unittest tests/test_query_cli.py`。
