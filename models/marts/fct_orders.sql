SELECT
    o.order_id,
    o.user_id,
    o.product_id,

    u.country,
    u.acquisition_channel,

    p.category,
    p.brand,

    o.order_time,
    o.order_date,
    o.quantity,
    o.unit_price,
    o.order_amount,
    o.payment_method

FROM {{ ref('stg_orders') }} o

LEFT JOIN {{ ref('stg_users') }} u
    ON o.user_id = u.user_id

LEFT JOIN {{ ref('stg_products') }} p
    ON o.product_id = p.product_id