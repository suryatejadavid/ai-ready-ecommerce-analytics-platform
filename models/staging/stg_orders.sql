SELECT
    CAST(order_id AS INTEGER) AS order_id,
    CAST(user_id AS INTEGER) AS user_id,
    CAST(product_id AS INTEGER) AS product_id,
    CAST(order_time AS TIMESTAMP) AS order_time,
    CAST(order_time AS DATE) AS order_date,
    CAST(quantity AS INTEGER) AS quantity,
    CAST(unit_price AS DOUBLE) AS unit_price,
    CAST(order_amount AS DOUBLE) AS order_amount,
    LOWER(TRIM(payment_method)) AS payment_method
FROM raw.orders
WHERE order_id IS NOT NULL