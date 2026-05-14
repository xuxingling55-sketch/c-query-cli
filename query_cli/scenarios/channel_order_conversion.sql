WITH regist_user AS (
    SELECT
        a.u_user,
        a.u_from AS os,
        DATE_FORMAT(STR_TO_DATE(CAST(a.day AS STRING), '%Y%m%d'), '%Y-%m') AS regist_month,
        c.regist_channel_label1,
        c.regist_channel_label2
    FROM aws.user_increase_new_add_day a
    LEFT JOIN aws.user_increase_channel_label_day c
        ON a.u_user = c.u_user
        AND a.day = c.day
    WHERE a.day BETWEEN ${start_day} AND ${end_day}
      AND a.u_from IN ('android', 'ios', 'harmony')
      AND a.user_sk > 0
),
order_user AS (
    SELECT
        u_user,
        COUNT(DISTINCT order_id) AS order_cnt,
        SUM(arrival_amount) AS arrival_amount
    FROM dws.topic_order_detail
    WHERE u_user IS NOT NULL
      AND is_test_user = 0
      AND status IN ('支付成功', '退款成功')
      AND original_amount >= 39
      AND paid_time_sk BETWEEN ${start_day} AND ${end_day}
    GROUP BY 1
)
SELECT
    r.regist_month,
    r.os,
    r.regist_channel_label1,
    r.regist_channel_label2,
    COUNT(DISTINCT r.u_user) AS regist_user_cnt,
    COUNT(DISTINCT CASE WHEN o.order_cnt > 0 THEN r.u_user END) AS pay_user_cnt,
    SUM(IFNULL(o.order_cnt, 0)) AS order_cnt,
    SUM(IFNULL(o.arrival_amount, 0)) AS arrival_amount,
    ROUND(COUNT(DISTINCT CASE WHEN o.order_cnt > 0 THEN r.u_user END) / NULLIF(COUNT(DISTINCT r.u_user), 0), 4) AS conversion_rate
FROM regist_user r
LEFT JOIN order_user o
    ON r.u_user = o.u_user
GROUP BY 1, 2, 3, 4
ORDER BY regist_month DESC, os, regist_channel_label1, regist_channel_label2
LIMIT ${limit}
