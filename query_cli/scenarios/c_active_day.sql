WITH user_daily_active AS (
    SELECT
        STR_TO_DATE(CAST(day AS STRING), '%Y%m%d') AS stat_date,
        u_user,
        MAX(business_user_pay_status_business) AS business_user_pay_status_business,
        MAX(business_user_pay_status_statistics) AS business_user_pay_status_statistics,
        MAX(mid_active_type) AS mid_active_type
    FROM dws.topic_user_active_detail_day
    WHERE client_os IN ('ios', 'android', 'harmony')
      AND is_test_user = 0
      AND day BETWEEN ${start_day} AND ${end_day}
      AND product_id IN ('01')
      AND active_user_attribution IN ('中学用户', '小学用户', 'c')
    GROUP BY 1, 2
),
user_daily_orders AS (
    SELECT
        STR_TO_DATE(CAST(paid_time_sk AS STRING), '%Y%m%d') AS stat_date,
        u_user,
        COUNT(DISTINCT order_id) AS user_order_cnt,
        SUM(sub_amount) AS user_amount
    FROM dws.topic_order_detail
    WHERE u_user IS NOT NULL
      AND original_amount >= 39
      AND business_gmv_attribution IN ('电销', '商业化')
      AND paid_time_sk BETWEEN ${start_day} AND ${end_day}
    GROUP BY 1, 2
),
daily_agg AS (
    SELECT
        a.stat_date,
        a.business_user_pay_status_business,
        a.business_user_pay_status_statistics,
        a.mid_active_type,
        SUM(1) AS active_cnt,
        SUM(CASE WHEN o.stat_date IS NOT NULL THEN 1 ELSE 0 END) AS pay_user_cnt,
        SUM(IFNULL(o.user_order_cnt, 0)) AS order_cnt,
        SUM(IFNULL(o.user_amount, 0)) AS pay_amount
    FROM user_daily_active a
    LEFT JOIN user_daily_orders o
        ON a.u_user = o.u_user
        AND a.stat_date = o.stat_date
    GROUP BY 1, 2, 3, 4
)
SELECT
    curr.stat_date,
    curr.business_user_pay_status_business,
    curr.business_user_pay_status_statistics,
    curr.mid_active_type,
    curr.active_cnt,
    curr.pay_user_cnt,
    curr.order_cnt,
    curr.pay_amount,
    IFNULL(ly.active_cnt, 0) AS active_cnt_ly,
    IFNULL(ly.pay_user_cnt, 0) AS pay_user_cnt_ly,
    IFNULL(ly.order_cnt, 0) AS order_cnt_ly,
    IFNULL(ly.pay_amount, 0) AS pay_amount_ly
FROM daily_agg curr
LEFT JOIN daily_agg ly
    ON IFNULL(curr.business_user_pay_status_business, '') = IFNULL(ly.business_user_pay_status_business, '')
    AND IFNULL(curr.business_user_pay_status_statistics, '') = IFNULL(ly.business_user_pay_status_statistics, '')
    AND IFNULL(curr.mid_active_type, '') = IFNULL(ly.mid_active_type, '')
    AND curr.stat_date = ADD_MONTHS(ly.stat_date, 12)
ORDER BY
    curr.stat_date DESC,
    curr.business_user_pay_status_business,
    curr.business_user_pay_status_statistics,
    curr.mid_active_type
LIMIT ${limit}
