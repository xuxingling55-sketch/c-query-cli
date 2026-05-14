SELECT
    a.day AS regist_day,
    a.regist_timestamp,
    a.u_user,
    a.user_sk,
    a.u_from AS os,
    a.channel,
    a.stage,
    c.regist_channel_label1,
    c.regist_channel_label2,
    c.regist_channel_label3,
    c.apk_channel,
    c.api_channel
FROM aws.user_increase_new_add_day a
LEFT JOIN aws.user_increase_channel_label_day c
    ON a.u_user = c.u_user
    AND a.day = c.day
WHERE a.day BETWEEN ${start_day} AND ${end_day}
  AND a.u_from IN ('android', 'ios', 'harmony')
  AND a.user_sk > 0
ORDER BY a.day DESC, a.regist_timestamp DESC
LIMIT ${limit}
