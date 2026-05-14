SELECT
    day,
    business_user_pay_status_business_day,
    business_gmv_attribution,
    COUNT(DISTINCT u_user) AS active_user_cnt,
    COUNT(DISTINCT pay_user_sk) AS pay_user_cnt,
    SUM(IFNULL(normal_price_order_cnt, 0)) AS order_cnt,
    SUM(IFNULL(normal_price_amount, 0)) AS normal_price_amount,
    ROUND(COUNT(DISTINCT pay_user_sk) / NULLIF(COUNT(DISTINCT u_user), 0), 4) AS conversion_rate
FROM aws.business_active_user_last_14_day
WHERE day BETWEEN ${start_day} AND ${end_day}
GROUP BY 1, 2, 3
ORDER BY day DESC, business_user_pay_status_business_day, business_gmv_attribution
LIMIT ${limit}
