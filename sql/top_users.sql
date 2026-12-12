SELECT user_name, count(*) AS listens
FROM stg.raw
GROUP BY user_name
ORDER BY listens DESC, user_name
LIMIT 10
