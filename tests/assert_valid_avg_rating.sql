SELECT
    review_date,
    category,
    brand,
    sentiment_label,
    avg_rating
FROM {{ ref('fct_customer_feedback_daily') }}
WHERE avg_rating < 1
   OR avg_rating > 5