SELECT
    event_date,
    category,
    campaign,
    device,
    experiment_id,
    cart_abandonment_rate
FROM {{ ref('fct_product_funnel_daily') }}
WHERE cart_abandonment_rate < 0
   OR cart_abandonment_rate > 1