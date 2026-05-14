SELECT
    day,
    business_user_pay_status_business_day,
    business_user_pay_status_business_month,
    business_user_pay_status_business_year,
    COUNT(DISTINCT u_user) AS active_user_cnt
FROM aws.business_active_user_last_14_day
WHERE day BETWEEN ${start_day} AND ${end_day}
GROUP BY 1, 2, 3, 4
ORDER BY day DESC,
         business_user_pay_status_business_day,
         business_user_pay_status_business_month,
         business_user_pay_status_business_year
LIMIT ${limit}
