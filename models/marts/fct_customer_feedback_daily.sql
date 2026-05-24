SELECT
    r.review_date,
    p.category,
    p.brand,
    r.sentiment_label,

    COUNT(*) AS total_reviews,
    ROUND(AVG(r.rating), 2) AS avg_rating,

    SUM(CASE WHEN r.sentiment_label = 'positive' THEN 1 ELSE 0 END) AS positive_reviews,
    SUM(CASE WHEN r.sentiment_label = 'neutral' THEN 1 ELSE 0 END) AS neutral_reviews,
    SUM(CASE WHEN r.sentiment_label = 'negative' THEN 1 ELSE 0 END) AS negative_reviews,

    SUM(r.delivery_issue_flag) AS delivery_issue_count,
    SUM(r.product_quality_issue_flag) AS product_quality_issue_count,
    SUM(r.support_issue_flag) AS support_issue_count,

    ROUND(
        SUM(CASE WHEN r.sentiment_label = 'negative' THEN 1 ELSE 0 END) * 1.0
        / NULLIF(COUNT(*), 0),
        4
    ) AS negative_review_rate

FROM {{ ref('stg_customer_reviews') }} r

LEFT JOIN {{ ref('stg_products') }} p
    ON r.product_id = p.product_id

GROUP BY
    r.review_date,
    p.category,
    p.brand,
    r.sentiment_label