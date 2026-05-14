# C端 query_cli

`c-query-cli` 是面向 C 端业务取数的本地 CLI，支持自然语言问题到 DSL、SQL、查询结果 CSV 的流程。

## 能力范围

- 注册、新增、渠道、活跃、订单、LTV、GMV、转化等 12 个内置取数场景。
- 用户未提供时间范围时会先澄清，不直接编造 SQL。
- SQL 输出包含思路摘要、可执行 SQL、输出字段和口径说明。
- 真实查库优先使用 `StarRocks`，超过 15 分钟后切换到 `SparkSQL`。

## 项目结构

本项目按 `AI-Data-Retrieval-Workflow` 的知识库结构整理，同时保留标准 Python 包结构：

```text
.cursor/knowledge/              # AI 可读的知识库索引层
├── SPEC.md
├── business-terms.md           # 业务术语入口
├── README.md
├── table-relations.md
├── sql-patterns.md
├── glossary/
├── business-context/
└── 【C端取数】/ddl/             # 当前取数场景依赖表的完整 DDL

.cursor/rules/                  # Cursor SQL 规则
code/sql/场景模板/               # 对齐原知识库的 SQL 索引层
docs/                           # Agent、飞书机器人、SQL 引擎规范
query_cli/                      # 可安装 Python 包与 CLI 源码
├── scenarios/                  # 唯一可执行 SQL 模板事实源
└── knowledge/                  # 随包分发的轻量知识说明
tests/                          # 单元测试
```

## 本地安装

```bash
cd /Users/hilda/Documents/GitHub/c-query-cli
python3 -m pip install -e ".[warehouse]"
```

安装后可以使用：

```bash
c-query-cli doctor
c-query-cli list
c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" --dry-run
```

也可以不安装，直接用 Python 模块入口：

```bash
python3 -m query_cli doctor
python3 -m query_cli ask "帮我查 2024年1月 注册用户的 LTV" --dry-run
```

## 数据库配置

真实取数前执行：

```bash
c-query-cli setup-warehouse
```

配置会写入本机：

```text
~/.config/c-query-cli/warehouse.env
```

该文件只保存在本机，不要提交到 Git，也不要写入聊天、文档、SQL 或运行 metadata。

## 真实取数

```bash
c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" \
  --output outputs/regist_ltv_202401.csv
```

如果只想看 SQL，不查库：

```bash
c-query-cli ask "帮我查 2024年1月 注册用户的 LTV" --dry-run
```

## SQL 与引擎规范

完整规范见 `docs/sql-engine-standards.md` 和 `.cursor/knowledge/SPEC.md`。核心要求：

- SQL 必须包含明确的时间或分区过滤，禁止全表扫描。
- SQL 使用 `JOIN` 时必须显式写明 `JOIN` 类型和 `ON` 条件。
- SQL 必须带 `LIMIT`，默认 `LIMIT 10000`，且不能超过 `10000`。
- 查询优先使用 `StarRocks`；超过 15 分钟后切换到 `SparkSQL`。
- 真实账号密码只通过 `setup-warehouse` 写入本机配置。

## 面向 Agent / 飞书机器人

- Agent 使用文档：`docs/agent-usage-guide.md`
- 飞书机器人提示词：`docs/feishu-bot-prompt.md`
- 知识库索引：`.cursor/knowledge/README.md`
- 业务术语：`.cursor/knowledge/business-terms.md`
- 表结构 DDL：`.cursor/knowledge/【C端取数】/ddl/`
- 随包知识包：`query_cli/knowledge/README.md`

## 测试

```bash
python3 -m unittest tests/test_query_cli.py
```
