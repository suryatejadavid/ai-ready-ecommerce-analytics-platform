SELECT
    order_date,
    category,
    country,
    acquisition_channel,

    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT user_id) AS purchasing_users,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(order_amount), 2) AS total_revenue,

    ROUND(
        SUM(order_amount) / NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS avg_order_value,

    ROUND(
        SUM(order_amount) / NULLIF(COUNT(DISTINCT user_id), 0),
        2
    ) AS revenue_per_purchasing_user

FROM {{ ref('fct_orders') }}

GROUP BY
    order_date,
    category,
    country,
    acquisition_channel