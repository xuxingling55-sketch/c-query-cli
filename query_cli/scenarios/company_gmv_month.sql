WITH monthly_agg_wide AS (
    SELECT
        DATE_TRUNC('month', DATE(paid_time)) AS stat_month,
        CASE
            WHEN good_kind_name_level_1 IN ('研学商品', '营课商品', '直播课')
                 OR good_kind_name_level_2 IN ('拓展课', '实物商品') THEN '新品'
            ELSE business_good_kind_name_level_1
        END AS business_good_kind_name_level_1,
        CASE
            WHEN good_kind_name_level_1 IN ('研学商品', '营课商品', '直播课') THEN good_kind_name_level_1
            WHEN good_kind_name_level_2 IN ('拓展课', '实物商品') THEN good_kind_name_level_2
            ELSE '常规商品'
        END AS product_tag,
        business_gmv_attribution,
        status,
        ROUND(SUM(sub_amount), 2) AS full_total_order_amount,
        COUNT(DISTINCT order_id) AS full_order_cnt,
        COUNT(DISTINCT u_user) AS full_pay_user_cnt,
        ROUND(SUM(CASE WHEN DAY(DATE(paid_time)) <= DAY(DATE_SUB(CURRENT_DATE(), 1)) THEN sub_amount ELSE 0 END), 2) AS mtd_total_order_amount,
        COUNT(DISTINCT CASE WHEN DAY(DATE(paid_time)) <= DAY(DATE_SUB(CURRENT_DATE(), 1)) THEN order_id END) AS mtd_order_cnt,
        COUNT(DISTINCT CASE WHEN DAY(DATE(paid_time)) <= DAY(DATE_SUB(CURRENT_DATE(), 1)) THEN u_user END) AS mtd_pay_user_cnt
    FROM dws.topic_order_detail
    WHERE u_user IS NOT NULL
      AND paid_time_sk BETWEEN ${start_day} AND ${end_day}
      AND original_amount >= 39
      AND business_gmv_attribution IS NOT NULL
    GROUP BY 1, 2, 3, 4, 5
),
monthly_joined AS (
    SELECT
        curr.stat_month,
        curr.business_good_kind_name_level_1,
        curr.product_tag,
        curr.business_gmv_attribution,
        curr.status,
        curr.full_total_order_amount,
        curr.full_order_cnt,
        curr.full_pay_user_cnt,
        curr.mtd_total_order_amount,
        curr.mtd_order_cnt,
        curr.mtd_pay_user_cnt,
        IFNULL(ly.full_total_order_amount, 0) AS ly_full_total_order_amount,
        IFNULL(ly.full_order_cnt, 0) AS ly_full_order_cnt,
        IFNULL(ly.full_pay_user_cnt, 0) AS ly_full_pay_user_cnt,
        IFNULL(ly.mtd_total_order_amount, 0) AS ly_mtd_total_order_amount,
        IFNULL(ly.mtd_order_cnt, 0) AS ly_mtd_order_cnt,
        IFNULL(ly.mtd_pay_user_cnt, 0) AS ly_mtd_pay_user_cnt
    FROM monthly_agg_wide curr
    LEFT JOIN monthly_agg_wide ly
        ON IFNULL(curr.business_good_kind_name_level_1, '') = IFNULL(ly.business_good_kind_name_level_1, '')
        AND IFNULL(curr.business_gmv_attribution, '') = IFNULL(ly.business_gmv_attribution, '')
        AND IFNULL(curr.product_tag, '') = IFNULL(ly.product_tag, '')
        AND IFNULL(curr.status, '') = IFNULL(ly.status, '')
        AND curr.stat_month = ADD_MONTHS(ly.stat_month, 12)
),
unpivoted_data AS (
    SELECT
        'FULL_MONTH' AS report_type,
        DATE_FORMAT(stat_month, '%Y-%m') AS stat_date,
        business_good_kind_name_level_1,
        product_tag,
        business_gmv_attribution,
        status,
        full_total_order_amount AS total_order_amount,
        full_order_cnt AS order_cnt,
        full_pay_user_cnt AS pay_user_cnt,
        ly_full_total_order_amount AS total_order_amount_ly,
        ly_full_order_cnt AS order_cnt_ly,
        ly_full_pay_user_cnt AS pay_user_cnt_ly
    FROM monthly_joined
    UNION ALL
    SELECT
        'MTD' AS report_type,
        DATE_FORMAT(stat_month, '%Y-%m') AS stat_date,
        business_good_kind_name_level_1,
        product_tag,
        business_gmv_attribution,
        status,
        mtd_total_order_amount AS total_order_amount,
        mtd_order_cnt AS order_cnt,
        mtd_pay_user_cnt AS pay_user_cnt,
        ly_mtd_total_order_amount AS total_order_amount_ly,
        ly_mtd_order_cnt AS order_cnt_ly,
        ly_mtd_pay_user_cnt AS pay_user_cnt_ly
    FROM monthly_joined
)
SELECT
    report_type,
    stat_date,
    business_good_kind_name_level_1,
    product_tag,
    business_gmv_attribution,
    status,
    total_order_amount,
    order_cnt,
    pay_user_cnt,
    total_order_amount_ly,
    order_cnt_ly,
    pay_user_cnt_ly
FROM unpivoted_data
UNION ALL
SELECT
    'MIX' AS report_type,
    stat_date,
    business_good_kind_name_level_1,
    product_tag,
    business_gmv_attribution,
    status,
    total_order_amount,
    order_cnt,
    pay_user_cnt,
    total_order_amount_ly,
    order_cnt_ly,
    pay_user_cnt_ly
FROM unpivoted_data
WHERE
    (stat_date = DATE_FORMAT(CURRENT_DATE(), '%Y-%m') AND report_type = 'MTD')
    OR
    (IFNULL(stat_date, '1970-01') <> DATE_FORMAT(CURRENT_DATE(), '%Y-%m') AND report_type = 'FULL_MONTH')
LIMIT ${limit}
