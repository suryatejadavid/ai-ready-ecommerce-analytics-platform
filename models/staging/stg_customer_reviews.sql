SELECT
    CAST(review_id AS INTEGER) AS review_id,
    CAST(user_id AS INTEGER) AS user_id,
    CAST(product_id AS INTEGER) AS product_id,
    CAST(review_time AS TIMESTAMP) AS review_time,
    CAST(review_time AS DATE) AS review_date,
    CAST(rating AS INTEGER) AS rating,
    LOWER(TRIM(review_text)) AS review_text,

    CASE
        WHEN rating >= 4 THEN 'positive'
        WHEN rating = 3 THEN 'neutral'
        ELSE 'negative'
    END AS sentiment_label,

    CASE
        WHEN LOWER(review_text) LIKE '%delivery%' THEN 1
        ELSE 0
    END AS delivery_issue_flag,

    CASE
        WHEN LOWER(review_text) LIKE '%quality%'
          OR LOWER(review_text) LIKE '%poor%'
          OR LOWER(review_text) LIKE '%damaged%'
        THEN 1
        ELSE 0
    END AS product_quality_issue_flag,

    CASE
        WHEN LOWER(review_text) LIKE '%support%' THEN 1
        ELSE 0
    END AS support_issue_flag

FROM raw.customer_reviews
WHERE review_id IS NOT NULL