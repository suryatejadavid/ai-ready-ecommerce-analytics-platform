SELECT
    e.event_date,
    p.category,
    e.campaign,
    e.device,
    e.experiment_id,

    COUNT(*) AS total_events,
    COUNT(DISTINCT e.user_id) AS unique_users,
    COUNT(DISTINCT e.session_id) AS unique_sessions,

    SUM(CASE WHEN e.event_type = 'product_view' THEN 1 ELSE 0 END) AS product_views,
    SUM(CASE WHEN e.event_type = 'add_to_cart' THEN 1 ELSE 0 END) AS add_to_carts,
    SUM(CASE WHEN e.event_type = 'checkout_start' THEN 1 ELSE 0 END) AS checkout_starts,
    SUM(CASE WHEN e.event_type = 'purchase' THEN 1 ELSE 0 END) AS purchases,

    CASE
        WHEN SUM(CASE WHEN e.event_type = 'product_view' THEN 1 ELSE 0 END) = 0
        THEN 0
        ELSE ROUND(
            SUM(CASE WHEN e.event_type = 'add_to_cart' THEN 1 ELSE 0 END) * 1.0
            / SUM(CASE WHEN e.event_type = 'product_view' THEN 1 ELSE 0 END),
            4
        )
    END AS view_to_cart_rate,

CASE
    WHEN SUM(CASE WHEN e.event_type = 'product_view' THEN 1 ELSE 0 END) = 0
    THEN 0
    ELSE ROUND(
        GREATEST(
            0,
            LEAST(
                1,
                SUM(CASE WHEN e.event_type = 'purchase' THEN 1 ELSE 0 END) * 1.0
                / SUM(CASE WHEN e.event_type = 'product_view' THEN 1 ELSE 0 END)
            )
        ),
        4
    )
END AS conversion_rate,

    CASE
        WHEN SUM(CASE WHEN e.event_type = 'add_to_cart' THEN 1 ELSE 0 END) = 0
        THEN 0
        ELSE ROUND(
            GREATEST(
                0,
                LEAST(
                    1,
                    1 - (
                        SUM(CASE WHEN e.event_type = 'purchase' THEN 1 ELSE 0 END) * 1.0
                        / SUM(CASE WHEN e.event_type = 'add_to_cart' THEN 1 ELSE 0 END)
                    )
                )
            ),
            4
        )
    END AS cart_abandonment_rate

FROM {{ ref('stg_events') }} e

LEFT JOIN {{ ref('stg_products') }} p
    ON e.product_id = p.product_id

GROUP BY
    e.event_date,
    p.category,
    e.campaign,
    e.device,
    e.experiment_id