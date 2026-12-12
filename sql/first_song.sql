WITH ranked AS (
    SELECT
        user_name,
        track_name,
        row_number() OVER (PARTITION BY user_name ORDER BY listened_at, track_name, id) AS rn
    FROM stg.raw
)
SELECT user_name, track_name
FROM ranked
WHERE rn = 1
ORDER BY user_name
