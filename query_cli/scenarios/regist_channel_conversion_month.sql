WITH base_data AS (
    SELECT
        a.u_user,
        a.u_from AS os,
        c.regist_channel_label1,
        c.regist_channel_label2,
        STR_TO_DATE(CAST(a.day AS STRING), '%Y%m%d') AS reg_date,
        DATE_TRUNC('month', STR_TO_DATE(CAST(a.day AS STRING), '%Y%m%d')) AS reg_month,
        DAY(STR_TO_DATE(CAST(a.day AS STRING), '%Y%m%d')) AS day_of_month,
        DAY(DATE_SUB(CURRENT_DATE(), 1)) AS mtd_limit_day
    FROM aws.user_increase_new_add_day a
    LEFT JOIN aws.user_increase_channel_label_day c
        ON a.u_user = c.u_user
        AND a.day = c.day
    WHERE a.u_from IN ('android', 'ios', 'harmony')
      AND a.user_sk > 0
      AND a.day BETWEEN ${start_day} AND ${end_day}
),
user_metrics AS (
    SELECT
        b.u_user,
        b.os,
        b.regist_channel_label1,
        b.regist_channel_label2,
        b.reg_date,
        b.reg_month,
        b.day_of_month,
        b.mtd_limit_day,
        IF(up.u_user IS NOT NULL, 1, 0) AS is_pay,
        IFNULL(up.amount, 0) AS pay_amount,
        IF(act.u_user IS NOT NULL, 1, 0) AS is_retention
    FROM base_data b
    LEFT JOIN (
        SELECT
            u_user,
            DATE_TRUNC('month', STR_TO_DATE(CAST(paid_time_sk AS STRING), '%Y%m%d')) AS pay_month,
            SUM(arrival_amount) AS amount
        FROM dw.fact_order_detail
        WHERE status IN ('支付成功', '退款成功')
          AND paid_time_sk BETWEEN ${start_day} AND ${end_day}
        GROUP BY 1, 2
    ) up
        ON b.u_user = up.u_user
        AND b.reg_month = up.pay_month
    LEFT JOIN (
        SELECT DISTINCT
            u_user,
            DATE_TRUNC('month', STR_TO_DATE(CAST(day AS STRING), '%Y%m%d')) AS active_month
        FROM aws.business_active_user_last_14_day
        WHERE day BETWEEN ${start_day} AND ${end_day}
    ) act
        ON b.u_user = act.u_user
        AND act.active_month = ADD_MONTHS(b.reg_month, 1)
),
monthly_agg_wide AS (
    SELECT
        reg_month,
        os,
        regist_channel_label1,
        regist_channel_label2,
        COUNT(u_user) AS full_install_users,
        SUM(is_pay) AS full_pay_user_num,
        SUM(pay_amount) AS full_pay_amount,
        SUM(is_retention) AS full_retention_users,
        COUNT(CASE WHEN day_of_month <= mtd_limit_day THEN u_user END) AS mtd_install_users,
        SUM(CASE WHEN day_of_month <= mtd_limit_day THEN is_pay ELSE 0 END) AS mtd_pay_user_num,
        SUM(CASE WHEN day_of_month <= mtd_limit_day THEN pay_amount ELSE 0 END) AS mtd_pay_amount,
        SUM(CASE WHEN day_of_month <= mtd_limit_day THEN is_retention ELSE 0 END) AS mtd_retention_users
    FROM user_metrics
    GROUP BY 1, 2, 3, 4
),
joined_with_ly AS (
    SELECT
        curr.*,
        ly.full_install_users AS ly_full_install_users,
        ly.full_pay_user_num AS ly_full_pay_user_num,
        ly.full_pay_amount AS ly_full_pay_amount,
        ly.full_retention_users AS ly_full_retention_users,
        ly.mtd_install_users AS ly_mtd_install_users,
        ly.mtd_pay_user_num AS ly_mtd_pay_user_num,
        ly.mtd_pay_amount AS ly_mtd_pay_amount,
        ly.mtd_retention_users AS ly_mtd_retention_users
    FROM monthly_agg_wide curr
    LEFT JOIN monthly_agg_wide ly
        ON ADD_MONTHS(curr.reg_month, -12) = ly.reg_month
        AND curr.os = ly.os
        AND IFNULL(curr.regist_channel_label1, '') = IFNULL(ly.regist_channel_label1, '')
        AND IFNULL(curr.regist_channel_label2, '') = IFNULL(ly.regist_channel_label2, '')
),
final_unpivot AS (
    SELECT
        reg_month,
        DATE_FORMAT(reg_month, '%Y-%m') AS report_month,
        os,
        regist_channel_label1,
        regist_channel_label2,
        'FULL_MONTH' AS report_type,
        full_install_users AS install_users,
        ly_full_install_users AS ly_install_users,
        full_pay_user_num AS pay_user_num,
        ly_full_pay_user_num AS ly_pay_user_num,
        full_pay_amount AS pay_amount,
        ly_full_pay_amount AS ly_pay_amount,
        full_retention_users AS retention_users,
        ly_full_retention_users AS ly_retention_users
    FROM joined_with_ly
    UNION ALL
    SELECT
        reg_month,
        DATE_FORMAT(reg_month, '%Y-%m') AS report_month,
        os,
        regist_channel_label1,
        regist_channel_label2,
        'MTD' AS report_type,
        mtd_install_users AS install_users,
        ly_mtd_install_users AS ly_install_users,
        mtd_pay_user_num AS pay_user_num,
        ly_mtd_pay_user_num AS ly_pay_user_num,
        mtd_pay_amount AS pay_amount,
        ly_mtd_pay_amount AS ly_pay_amount,
        mtd_retention_users AS retention_users,
        ly_mtd_retention_users AS ly_retention_users
    FROM joined_with_ly
)
SELECT
    report_type,
    report_month,
    os,
    regist_channel_label1,
    regist_channel_label2,
    install_users,
    ly_install_users,
    pay_user_num,
    ly_pay_user_num,
    pay_amount,
    ly_pay_amount,
    retention_users,
    ly_retention_users
FROM final_unpivot
UNION ALL
SELECT
    'MIX' AS report_type,
    report_month,
    os,
    regist_channel_label1,
    regist_channel_label2,
    install_users,
    ly_install_users,
    pay_user_num,
    ly_pay_user_num,
    pay_amount,
    ly_pay_amount,
    retention_users,
    ly_retention_users
FROM final_unpivot
WHERE
    (reg_month = DATE_TRUNC('month', CURRENT_DATE()) AND report_type = 'MTD')
    OR
    (reg_month <> DATE_TRUNC('month', CURRENT_DATE()) AND report_type = 'FULL_MONTH')
LIMIT ${limit}
