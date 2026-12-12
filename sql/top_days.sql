WITH per_day AS (
    SELECT user_name, CAST(listened_at AS DATE) AS listen_date, count(*) AS listens
    FROM stg.raw
    GROUP BY user_name, CAST(listened_at AS DATE)
),
ranked AS (
    SELECT
        *,
        row_number() OVER (PARTITION BY user_name ORDER BY listens DESC, listen_date) AS day_rank
    FROM per_day
)
SELECT user_name, listen_date, listens
FROM ranked
WHERE day_rank <= 3
ORDER BY user_name, listens DESC, listen_date
