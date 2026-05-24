from agent.query_runner import run_query


def question_to_sql(question: str) -> str:
    q = question.lower()

    if "revenue" in q and "category" in q:
        return """
        SELECT
            category,
            ROUND(SUM(total_revenue), 2) AS revenue
        FROM main_analytics.fct_revenue_daily
        GROUP BY category
        ORDER BY revenue DESC
        LIMIT 10
        """

    if "revenue" in q and "country" in q:
        return """
        SELECT
            country,
            ROUND(SUM(total_revenue), 2) AS revenue
        FROM main_analytics.fct_revenue_daily
        GROUP BY country
        ORDER BY revenue DESC
        LIMIT 10
        """

    if "conversion" in q:
        return """
        SELECT
            campaign,
            ROUND(AVG(conversion_rate), 4) AS avg_conversion_rate
        FROM main_analytics.fct_product_funnel_daily
        GROUP BY campaign
        ORDER BY avg_conversion_rate DESC
        LIMIT 10
        """

    if "cart abandonment" in q:
        return """
        SELECT
            campaign,
            ROUND(AVG(cart_abandonment_rate), 4) AS avg_cart_abandonment_rate
        FROM main_analytics.fct_product_funnel_daily
        GROUP BY campaign
        ORDER BY avg_cart_abandonment_rate DESC
        LIMIT 10
        """

    if "negative review" in q or "negative reviews" in q:
        return """
        SELECT
            category,
            ROUND(AVG(negative_review_rate), 4) AS avg_negative_review_rate,
            SUM(total_reviews) AS total_reviews
        FROM main_analytics.fct_customer_feedback_daily
        GROUP BY category
        ORDER BY avg_negative_review_rate DESC
        LIMIT 10
        """

    if "delivery issue" in q or "delivery issues" in q:
        return """
        SELECT
            category,
            SUM(delivery_issue_count) AS delivery_issues
        FROM main_analytics.fct_customer_feedback_daily
        GROUP BY category
        ORDER BY delivery_issues DESC
        LIMIT 10
        """

    return """
    SELECT 'I do not know how to answer this question yet.' AS message
    """


if __name__ == "__main__":
    question = input("Ask a business question: ")

    sql = question_to_sql(question)

    print("\nGenerated SQL:")
    print(sql)

    result = run_query(sql)

    print("\nResult:")
    print(result)