SELECT count(DISTINCT user_name) AS users
FROM stg.raw
WHERE CAST(listened_at AS DATE) = DATE '2019-03-01'
