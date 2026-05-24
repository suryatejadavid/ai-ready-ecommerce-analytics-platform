SELECT
    CAST(event_id AS INTEGER) AS event_id,
    CAST(user_id AS INTEGER) AS user_id,
    CAST(product_id AS INTEGER) AS product_id,
    LOWER(TRIM(event_type)) AS event_type,
    CAST(event_time AS TIMESTAMP) AS event_time,
    CAST(event_time AS DATE) AS event_date,
    LOWER(TRIM(device)) AS device,
    LOWER(TRIM(campaign)) AS campaign,
    LOWER(TRIM(experiment_id)) AS experiment_id,
    TRIM(session_id) AS session_id
FROM raw.events
WHERE event_id IS NOT NULL