SELECT
    user_id,
    user_name,
    email,
    signup_date,
    country,
    acquisition_channel
FROM {{ ref('stg_users') }}