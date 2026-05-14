SELECT
    a.day AS regist_day,
    a.u_from AS os,
    a.channel,
    a.stage,
    COUNT(DISTINCT a.u_user) AS regist_user_cnt
FROM aws.user_increase_new_add_day a
WHERE a.day BETWEEN ${start_day} AND ${end_day}
  AND a.u_from IN ('android', 'ios', 'harmony')
  AND a.user_sk > 0
GROUP BY 1, 2, 3, 4
ORDER BY regist_day DESC, os, channel, stage
LIMIT ${limit}
