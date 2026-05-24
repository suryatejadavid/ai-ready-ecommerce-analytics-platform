SELECT
    order_date,
    category,
    country,
    acquisition_channel,
    total_revenue
FROM {{ ref('fct_revenue_daily') }}
WHERE total_revenue < 0