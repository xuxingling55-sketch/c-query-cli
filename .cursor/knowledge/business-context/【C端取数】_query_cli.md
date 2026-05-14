# C端 query_cli 业务背景

## 产品定位

`c-query-cli` 是给业务方和 Agent 使用的本地取数工具。它把自然语言问题转换为结构化 DSL，再渲染为符合规范的 SQL，最后连接数仓执行并导出 CSV。

## 取数链路

```text
业务问题
  ↓
意图识别与时间解析
  ↓
QueryDSL
  ↓
场景 SQL 模板
  ↓
SQL 规范校验
  ↓
StarRocks 执行
  ↓ 超过 15 分钟
SparkSQL fallback
  ↓
CSV 结果
```

## 澄清机制

以下情况必须先反问，不允许继续生成或执行 SQL：

- 用户没有提供时间范围。
- 用户只说“转化”，但没有说明是注册转化、渠道订单转化还是活跃用户转化。
- 用户提出的指标不在内置场景中，且无法映射到已知口径。

## 业务边界

- C 端活跃优先使用 `aws.business_active_user_last_14_day`，该表不代表全公司活跃。
- 订单和 GMV 使用 `dws.topic_order_detail`，注意该表是子订单粒度。
- 注册和渠道分析依赖 `aws.user_increase_new_add_day` 与 `aws.user_increase_channel_label_day`。

## 交付对象

- 业务同事：通过自然语言提问，获得 CSV 或 SQL。
- Agent：读取 `docs/agent-usage-guide.md` 后自动调用 CLI。
- 飞书机器人：读取 `docs/feishu-bot-prompt.md` 后作为后端取数执行器。
- 维护人：通过 `tests/test_query_cli.py` 和 `.cursor/knowledge` 维护口径一致性。
