WITH bounds AS (
    SELECT min(CAST(listened_at AS DATE)) AS first_day, max(CAST(listened_at AS DATE)) AS last_day
    FROM stg.raw
),
calendar AS (
    SELECT CAST(day AS DATE) AS day
    FROM bounds, UNNEST(generate_series(first_day, last_day, INTERVAL 1 DAY)) AS t(day)
),
totals AS (
    SELECT count(DISTINCT user_name) AS total_users FROM stg.raw
),
active AS (
    SELECT c.day, count(DISTINCT r.user_name) AS active_users
    FROM calendar c
    LEFT JOIN stg.raw r
        ON CAST(r.listened_at AS DATE) BETWEEN c.day - 6 AND c.day
    GROUP BY c.day
)
SELECT
    active.day,
    active.active_users,
    round(100.0 * active.active_users / nullif(totals.total_users, 0), 2) AS percentage_active
FROM active, totals
ORDER BY active.day
