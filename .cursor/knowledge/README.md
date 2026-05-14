# C端 query_cli 知识库索引

> 目标：按 `AI-Data-Retrieval-Workflow` 的知识库结构，把 `c-query-cli` 的业务口径、表关系、SQL 模板和运行规则整理成 AI 可读、人可维护的知识层。

## 目录结构

```text
.cursor/knowledge/
├── SPEC.md
├── README.md
├── business-terms.md
├── table-relations.md
├── sql-patterns.md
├── glossary/
│   └── 【C端取数】_query_cli.md
└── business-context/
    └── 【C端取数】_query_cli.md

.cursor/rules/
└── sql-standards.mdc

code/sql/
└── 场景模板/
    └── README.md

query_cli/scenarios/
└── *.sql
```

## 模块职责

| 模块 | 文件 | 回答什么问题 |
|---|---|---|
| 业务术语 | `business-terms.md` | 业务同事常说的注册、活跃、订单、LTV、GMV、转化分别是什么 |
| 业务知识字典 | `glossary/【C端取数】_query_cli.md` | 核心指标是什么、怎么算、用哪些表 |
| 表间关联关系 | `table-relations.md` | 注册、渠道、活跃、订单之间怎么 JOIN |
| 标准 SQL 参考库 | `sql-patterns.md` | 当前 CLI 内置哪些高频场景，模板在哪里 |
| 业务背景知识 | `business-context/【C端取数】_query_cli.md` | 自然语言取数链路和执行流程如何运转 |
| SQL 规则 | `.cursor/rules/sql-standards.mdc` | 写 SQL 时自动生效的规范 |
| 可执行模板 | `query_cli/scenarios/*.sql` | CLI 实际渲染和执行的 SQL 模板 |

## 单一事实源

- 业务术语入口以 `business-terms.md` 为准，详细计算方式引用 `glossary/【C端取数】_query_cli.md`。
- 可执行 SQL 模板以 `query_cli/scenarios/*.sql` 为准。
- 场景注册、标题、指标、维度和校验说明以 `query_cli/scenarios/__init__.py` 为准。
- SQL 与查询引擎规范以 `docs/sql-engine-standards.md` 和 `.cursor/rules/sql-standards.mdc` 为准。
- 业务方/Agent 使用说明以 `README.md`、`docs/agent-usage-guide.md`、`docs/feishu-bot-prompt.md` 为准。
