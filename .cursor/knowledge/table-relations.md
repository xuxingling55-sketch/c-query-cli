# C端 query_cli 表间关联关系

## 注册表与渠道标签表

| 左表 | 右表 | 关联键 | 用途 |
|---|---|---|---|
| `aws.user_increase_new_add_day` | `aws.user_increase_channel_label_day` | `a.u_user = c.u_user AND a.day = c.day` | 给注册用户补充一级、二级、三级渠道标签 |

```sql
FROM aws.user_increase_new_add_day a
LEFT JOIN aws.user_increase_channel_label_day c
    ON a.u_user = c.u_user
    AND a.day = c.day
```

## 注册用户与订单表

| 左表 | 右表 | 关联键 | 用途 |
|---|---|---|---|
| 注册 cohort | `dws.topic_order_detail` | `r.u_user = o.u_user` | 统计注册用户 LTV、订单转化、付费用户 |

注意：

- 订单时间使用 `paid_time_sk`。
- 订单量使用 `COUNT(DISTINCT order_id)`。
- 金额字段按场景选择 `arrival_amount`、`order_amount` 或 `sub_amount`。

## 注册用户与活跃表

| 左表 | 右表 | 关联键 | 用途 |
|---|---|---|---|
| 注册 cohort | `aws.business_active_user_last_14_day` | `r.user_sk = a.user_sk` 或模板内明确用户键 | 统计渠道活跃留存 |

注意：

- `aws.business_active_user_last_14_day` 只代表 C 端/私域活跃。
- 留存窗口必须由 SQL 模板明确限定。

## 活跃表与订单字段

`aws.business_active_user_last_14_day` 已包含活跃、付费分层和部分转化相关字段。活跃转化类场景优先使用该表内字段，避免跨表重复 JOIN 造成用户数膨胀。

## 商品与 GMV 归属

商品 GMV 场景统一使用 `dws.topic_order_detail`：

- 商品 2.0 类目：`good_kind_name_level_1`、`good_kind_name_level_2`
- 策略组商品类目：`business_good_kind_name_level_1`
- GMV 归属：`business_gmv_attribution`

商品类目字段不可混用，输出时必须明确字段名。
