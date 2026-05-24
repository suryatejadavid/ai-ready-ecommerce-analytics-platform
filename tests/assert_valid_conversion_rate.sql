SELECT
    event_date,
    category,
    campaign,
    device,
    experiment_id,
    conversion_rate
FROM {{ ref('fct_product_funnel_daily') }}
WHERE conversion_rate < 0
   OR conversion_rate > 1