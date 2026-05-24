SELECT
    review_date,
    category,
    brand,
    sentiment_label,
    negative_review_rate
FROM {{ ref('fct_customer_feedback_daily') }}
WHERE negative_review_rate < 0
   OR negative_review_rate > 1