SELECT
    CAST(user_id AS INTEGER) AS user_id,
    LOWER(TRIM(user_name)) AS user_name,
    LOWER(TRIM(email)) AS email,
    CAST(signup_date AS DATE) AS signup_date,
    TRIM(country) AS country,
    TRIM(acquisition_channel) AS acquisition_channel
FROM raw.users
WHERE user_id IS NOT NULL