SELECT
    good_kind_name_level_1,
    good_kind_name_level_2,
    business_good_kind_name_level_1,
    business_good_kind_name_level_2,
    business_gmv_attribution,
    status,
    SUM(sub_amount) AS sub_amount,
    COUNT(DISTINCT order_id) AS order_cnt,
    COUNT(DISTINCT u_user) AS pay_user_cnt
FROM dws.topic_order_detail
WHERE u_user IS NOT NULL
  AND is_test_user = 0
  AND original_amount >= 39
  AND paid_time_sk BETWEEN ${start_day} AND ${end_day}
GROUP BY 1, 2, 3, 4, 5, 6
ORDER BY sub_amount DESC
LIMIT ${limit}
