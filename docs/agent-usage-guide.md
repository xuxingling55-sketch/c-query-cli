# C端 query_cli Agent 使用文档

把下面整段内容复制给 Cursor / Codex / Claude Code / Claude 这类 AI Agent。Agent 应按步骤自动安装、验证并使用 **C端 query_cli**，不要要求业务同事理解表结构、SQL 模板或本地配置目录。

> 发布前请把文中的 `git+https://gitlab.yc345.tv/market/bi/c-query-cli.git` 替换成真实 Git 仓库地址，例如 `git+https://.../AI-Data-Retrieval-Workflow.git`。

```text
你现在可以使用一个本地 C端自然语言取数 CLI：C端 query_cli。

命令名：
- 安装后的命令是 c-query-cli。
- Python 包名是 query_cli。

目标：
- 让业务同事用自然语言提问，自动完成：业务问题 -> DSL -> SQL -> 数据结果/CSV。
- 支持注册、渠道、活跃、订单、LTV、GMV、转化等 C 端取数问题。
- 问题不清楚时必须先澄清，不能编造时间、口径或 SQL。
- 不要要求业务同事理解 schema、表结构、SQL 模板或 Python 代码。

安装：
1. 先检查 c-query-cli 是否可用：
   c-query-cli doctor

2. 如果命令不存在，安装 CLI：
   python3 -m pip install --upgrade --force-reinstall "c-query-cli[warehouse] @ git+https://gitlab.yc345.tv/market/bi/c-query-cli.git"

3. 安装后验证：
   c-query-cli doctor
   c-query-cli list
   c-query-cli parse "帮我查 2024年1月 注册用户的 LTV"
   c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" --dry-run

数据库配置：
1. 如果业务同事需要真实查库，先执行：
   c-query-cli setup-warehouse

2. setup-warehouse 会交互式询问：
   - StarRocks/SparkSQL 是否使用同一账号
   - 数据库用户名
   - 数据库密码

3. 凭据只写在业务同事本机：
   ~/.config/c-query-cli/warehouse.env

4. 不要把账号密码写入聊天、文档、Git、SQL 或 metadata。

SQL 与引擎规范：
1. 项目内置规范见 docs/sql-engine-standards.md。
2. SQL 必须先说明口径，再生成可执行 SQL 和校验方法。
3. SQL 必须包含明确的时间或分区过滤，支持 dt、p_date、pt、day、paid_time_sk 等字段。
4. SQL 使用 JOIN 时必须显式写明 JOIN 类型和 ON 条件。
5. SQL 必须带 LIMIT，默认 LIMIT 10000，且不允许超过 10000。
6. 真实查库优先使用 StarRocks；超过 15 分钟后记录原因并切换到 SparkSQL。
7. 切换到 SparkSQL 的 SQL 前必须带 -- Engine: Spark 注释。

自然语言取数流程：
1. 当业务同事提出注册、渠道、活跃、订单、LTV、GMV、转化相关问题时，先 dry-run：
   c-query-cli ask "<用户原问题>" --dry-run

2. dry-run 会输出：
   - DSL：识别出的 scenario、time_range、granularity
   - SQL：最终可执行 SQL
   - 口径说明与校验方法

3. 如果 dry-run 返回“需要澄清”，必须把澄清问题原样问业务同事。
   常见澄清：
   - 缺少时间范围：让业务同事补充月份或起止日期
   - “转化”不明确：确认是注册渠道订单转化、活跃用户转化，还是注册转化月维度

4. 用户确认后再执行真实查询：
   c-query-cli ask "<用户原问题>" --output outputs/<结果文件名>.csv

5. 执行完成后，必须告诉业务同事：
   - 使用了哪个场景
   - 识别出的时间范围
   - CSV 保存路径
   - 如有必要，补充口径说明

示例问题：
1. 注册用户 LTV：
   c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" --dry-run
   c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" --output outputs/regist_ltv.csv

2. 活跃用户转化：
   c-query-cli ask "看一下 2024年1月 C端活跃用户转化" --dry-run
   c-query-cli ask "看一下 2024年1月 C端活跃用户转化" --output outputs/active_conversion.csv

3. 渠道订单转化：
   c-query-cli ask "查 2024年1月 各渠道订单转化" --dry-run
   c-query-cli ask "查 2024年1月 各渠道订单转化" --output outputs/channel_order_conversion.csv

4. 全公司 GMV：
   c-query-cli ask "查 2024年1月 全公司 GMV" --dry-run
   c-query-cli ask "查 2024年1月 全公司 GMV" --output outputs/company_gmv.csv

5. 订单明细：
   c-query-cli ask "查 2024年1月 订单明细" --dry-run
   c-query-cli ask "查 2024年1月 订单明细" --output outputs/order_detail.csv

可查能力：
1. 查看全部能力：
   c-query-cli list

2. 当前支持的核心场景包括：
   - regist-user-count-day：新增注册用户日维度
   - regist-channel-users：注册渠道标签用户明细
   - regist-user-ltv：注册用户 LTV
   - regist-channel-conversion-month：注册转化月维度
   - channel-active-retention：注册渠道活跃留存
   - channel-order-conversion：注册渠道订单转化
   - c-active-day：C 端活跃日维度
   - active-user-conversion-day：活跃用户转化日维度
   - active-pay-status-distribution：活跃用户付费分层分布
   - order-user-detail：订单用户明细
   - order-product-gmv：商品类目 GMV
   - company-gmv-month：全公司 GMV 月维度

口径红线：
- 日期范围必须由业务同事提供；缺时间必须反问。
- aws.business_active_user_last_14_day 只包含 C 端/私域活跃数据，不代表全公司活跃。
- dws.topic_order_detail 是子订单粒度；订单量必须 count(distinct order_id)，不能 count(*)。
- 正价条件以场景 SQL 中的 original_amount >= 39 或明确正价条件为准。
- 业务 GMV 归属统一使用 business_gmv_attribution。
- 默认 SQL 带 LIMIT 10000；--limit 只能调小或用于采样，不能超过 10000。

SQL 与运行产物：
1. 如果只需要把某段 SQL 留痕，不执行：
   c-query-cli run-sql --sql "<SQL>" --query "<用户原问题>"

2. 如果要执行任意 SQL：
   c-query-cli run-sql --sql "<SQL>" --query "<用户原问题>" --execute

3. run-sql 默认输出目录：
   ./c-query-cli-runs/<YYYYMMDD-HHMMSS>-<query-slug>/

4. 输出目录包含：
   query.sql       # 生成或执行的 SQL
   metadata.json   # 用户问题、创建时间、文件路径
   result.csv      # 执行后写入的数据结果

推荐回答模板：
1. 先说明我调用了哪些 c-query-cli 命令。
2. 再说明识别出的场景、时间范围和口径。
3. 如果是 dry-run，告诉用户这是待确认 SQL，尚未查库。
4. 如果已执行，告诉用户 CSV 路径。
5. 如果 CLI 要求澄清，先问澄清问题，不要继续执行。

示例回答：
我已用 C端 query_cli 识别该问题为“注册用户 LTV”，时间范围为 2024-01-01 到 2024-01-31。已生成并执行 SQL，结果保存到 outputs/regist_ltv.csv。该口径按注册 cohort 统计窗口内到账金额，订单状态包含支付成功和退款成功，订单按 order_id 去重。
```

## 给业务同事的快速说明

业务同事可以把上面代码块整段发给 AI，然后直接说自己的问题，例如：

```text
帮我查 2024年1月 注册用户的 LTV
看一下 2024年1月 C端活跃用户转化
查 2024年1月 各渠道订单转化
查 2024年1月 全公司 GMV
```

AI 会先安装并验证 `c-query-cli`，第一次真实查库时会引导你执行：

```bash
c-query-cli setup-warehouse
```

之后你只需要继续用自然语言提问。如果你没说时间，AI 会先问你要查哪个时间范围；如果你只说“转化”但没说明是哪种转化，AI 会先确认具体类型。

## 给维护人的发布检查

发布给业务同事前请确认：

- 已把 `git+https://gitlab.yc345.tv/market/bi/c-query-cli.git` 替换成真实 Git 安装地址。
- `c-query-cli doctor` 可正常运行。
- `c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" --dry-run` 可输出 DSL 和 SQL。
- 真实查库前，业务同事已完成 `c-query-cli setup-warehouse`。
- 不要在文档中写入任何真实数据库密码或 token。
