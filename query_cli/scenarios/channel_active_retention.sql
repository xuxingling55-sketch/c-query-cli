WITH regist_user AS (
    SELECT
        a.u_user,
        a.u_from AS os,
        DATE_TRUNC('month', STR_TO_DATE(CAST(a.day AS STRING), '%Y%m%d')) AS reg_month,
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
active_user AS (
    SELECT DISTINCT
        u_user,
        DATE_TRUNC('month', STR_TO_DATE(CAST(day AS STRING), '%Y%m%d')) AS active_month
    FROM aws.business_active_user_last_14_day
    WHERE day BETWEEN ${start_day} AND ${end_day}
)
SELECT
    DATE_FORMAT(r.reg_month, '%Y-%m') AS regist_month,
    DATE_FORMAT(a.active_month, '%Y-%m') AS active_month,
    r.os,
    r.regist_channel_label1,
    r.regist_channel_label2,
    COUNT(DISTINCT r.u_user) AS regist_user_cnt,
    COUNT(DISTINCT a.u_user) AS active_user_cnt,
    ROUND(COUNT(DISTINCT a.u_user) / NULLIF(COUNT(DISTINCT r.u_user), 0), 4) AS active_retention_rate
FROM regist_user r
LEFT JOIN active_user a
    ON r.u_user = a.u_user
    AND a.active_month >= r.reg_month
GROUP BY 1, 2, 3, 4, 5
ORDER BY regist_month DESC, active_month DESC, os, regist_channel_label1, regist_channel_label2
LIMIT ${limit}
