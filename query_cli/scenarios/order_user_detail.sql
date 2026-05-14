SELECT
    paid_time_sk,
    paid_time,
    order_id,
    u_user,
    user_sk,
    status,
    business_gmv_attribution,
    business_user_pay_status_business,
    good_id,
    good_name,
    good_kind_name_level_1,
    good_kind_name_level_2,
    business_good_kind_name_level_1,
    business_good_kind_name_level_2,
    order_amount,
    sub_amount,
    arrival_amount,
    original_amount,
    total_refund_amt
FROM dws.topic_order_detail
WHERE u_user IS NOT NULL
  AND is_test_user = 0
  AND paid_time_sk BETWEEN ${start_day} AND ${end_day}
ORDER BY paid_time_sk DESC, paid_time DESC
LIMIT ${limit}
