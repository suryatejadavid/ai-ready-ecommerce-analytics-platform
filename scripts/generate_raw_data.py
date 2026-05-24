import json
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from faker import Faker

fake = Faker()

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

random.seed(42)
Faker.seed(42)


def generate_users(num_users=2000):
    rows = []

    for user_id in range(1, num_users + 1):
        rows.append({
            "user_id": user_id,
            "user_name": fake.name(),
            "email": fake.email(),
            "signup_date": fake.date_between(start_date="-2y", end_date="today"),
            "country": random.choice(["US", "India", "Canada", "UK", "Germany"]),
            "acquisition_channel": random.choice(
                ["organic", "paid_search", "email", "social", "referral"]
            )
        })

    df = pd.DataFrame(rows)
    df.to_csv(RAW_DIR / "users.csv", index=False)
    print(f"Generated users.csv with {len(df)} rows")


def generate_products(num_products=500):
    categories = ["electronics", "fashion", "home", "beauty", "sports"]

    rows = []

    for product_id in range(1, num_products + 1):
        category = random.choice(categories)

        rows.append({
            "product_id": product_id,
            "product_name": f"{category}_{fake.word()}_{product_id}",
            "category": category,
            "brand": fake.company(),
            "price": round(random.uniform(10, 500), 2)
        })

    df = pd.DataFrame(rows)
    df.to_csv(RAW_DIR / "products.csv", index=False)
    print(f"Generated products.csv with {len(df)} rows")


def generate_orders(num_orders=5000):
    rows = []

    start_date = datetime.today() - timedelta(days=60)

    for order_id in range(1, num_orders + 1):
        order_time = start_date + timedelta(
            days=random.randint(0, 59),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )

        quantity = random.randint(1, 5)
        unit_price = round(random.uniform(10, 500), 2)

        rows.append({
            "order_id": order_id,
            "user_id": random.randint(1, 2000),
            "product_id": random.randint(1, 500),
            "order_time": order_time,
            "quantity": quantity,
            "unit_price": unit_price,
            "order_amount": round(quantity * unit_price, 2),
            "payment_method": random.choice(["credit_card", "paypal", "apple_pay", "gift_card"])
        })

    df = pd.DataFrame(rows)
    df.to_csv(RAW_DIR / "orders.csv", index=False)
    print(f"Generated orders.csv with {len(df)} rows")


def generate_events(num_events=20000):
    event_types = ["product_view", "add_to_cart", "checkout_start", "purchase"]
    devices = ["mobile", "desktop", "tablet"]
    campaigns = ["summer_sale", "email_push", "paid_search", "organic", "retargeting"]
    experiments = ["exp_101", "exp_102", "exp_103", "control"]

    start_date = datetime.today() - timedelta(days=60)

    output_file = RAW_DIR / "events.jsonl"

    with output_file.open("w") as f:
        for event_id in range(1, num_events + 1):
            event_time = start_date + timedelta(
                days=random.randint(0, 59),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )

            row = {
                "event_id": event_id,
                "user_id": random.randint(1, 2000),
                "product_id": random.randint(1, 500),
                "event_type": random.choices(
                    event_types,
                    weights=[0.60, 0.25, 0.10, 0.05],
                    k=1
                )[0],
                "event_time": event_time.isoformat(),
                "metadata": {
                    "device": random.choice(devices),
                    "campaign": random.choice(campaigns),
                    "experiment_id": random.choice(experiments),
                    "session_id": fake.uuid4()
                }
            }

            f.write(json.dumps(row) + "\n")

    print(f"Generated events.jsonl with {num_events} rows")


def generate_customer_reviews(num_reviews=3000):
    positive_reviews = [
        "Great product and fast delivery",
        "Loved the quality and packaging",
        "Very satisfied with the purchase",
        "Excellent value for money",
        "Product works exactly as expected"
    ]

    negative_reviews = [
        "Delivery was late and packaging was damaged",
        "Product quality was poor",
        "Item stopped working after a few days",
        "The product did not match the description",
        "Customer support was not helpful"
    ]

    neutral_reviews = [
        "Product is okay for the price",
        "Average experience overall",
        "Delivery was fine but product could be better",
        "Not bad, but not great either",
        "The item is acceptable"
    ]

    output_file = RAW_DIR / "customer_reviews.jsonl"

    with output_file.open("w") as f:
        for review_id in range(1, num_reviews + 1):
            sentiment_group = random.choices(
                ["positive", "negative", "neutral"],
                weights=[0.55, 0.30, 0.15],
                k=1
            )[0]

            if sentiment_group == "positive":
                review_text = random.choice(positive_reviews)
                rating = random.choice([4, 5])
            elif sentiment_group == "negative":
                review_text = random.choice(negative_reviews)
                rating = random.choice([1, 2])
            else:
                review_text = random.choice(neutral_reviews)
                rating = 3

            row = {
                "review_id": review_id,
                "user_id": random.randint(1, 2000),
                "product_id": random.randint(1, 500),
                "review_time": (
                    datetime.today() - timedelta(days=random.randint(0, 60))
                ).isoformat(),
                "rating": rating,
                "review_text": review_text
            }

            f.write(json.dumps(row) + "\n")

    print(f"Generated customer_reviews.jsonl with {num_reviews} rows")


import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--scale",
        choices=["small", "medium", "large"],
        default="small"
    )

    args = parser.parse_args()

    if args.scale == "small":
        generate_users(num_users=2_000)
        generate_products(num_products=500)
        generate_orders(num_orders=5_000)
        generate_events(num_events=20_000)
        generate_customer_reviews(num_reviews=3_000)

    elif args.scale == "medium":
        generate_users(num_users=25_000)
        generate_products(num_products=5_000)
        generate_orders(num_orders=100_000)
        generate_events(num_events=250_000)
        generate_customer_reviews(num_reviews=25_000)

    elif args.scale == "large":
        generate_users(num_users=100_000)
        generate_products(num_products=10_000)
        generate_orders(num_orders=500_000)
        generate_events(num_events=1_000_000)
        generate_customer_reviews(num_reviews=100_000)

    print(f"\nRaw data generation completed for {args.scale} scale.")