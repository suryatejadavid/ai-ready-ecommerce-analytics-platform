SELECT
    CAST(product_id AS INTEGER) AS product_id,
    LOWER(TRIM(product_name)) AS product_name,
    LOWER(TRIM(category)) AS category,
    LOWER(TRIM(brand)) AS brand,
    CAST(price AS DOUBLE) AS price
FROM raw.products
WHERE product_id IS NOT NULL