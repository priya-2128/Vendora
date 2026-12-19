"""
Generate realistic sample sales CSV files for demo purposes.
Run: python data/generate_sample_data.py
Produces: data/sales_2023.csv, data/sales_2024.csv
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

random.seed(42)
np.random.seed(42)

# ── Reference data ────────────────────────────────────────────────────────────
PRODUCTS = [
    ("Wireless Headphones",   "Electronics",    1299),
    ("Smart Watch",           "Electronics",    3499),
    ("Laptop Stand",          "Accessories",     799),
    ("Mechanical Keyboard",   "Accessories",    1899),
    ("USB-C Hub",             "Accessories",     599),
    ("Running Shoes",         "Footwear",       2499),
    ("Casual Sneakers",       "Footwear",       1799),
    ("Formal Leather Shoes",  "Footwear",       3299),
    ("Cotton T-Shirt",        "Clothing",        399),
    ("Denim Jeans",           "Clothing",        999),
    ("Winter Jacket",         "Clothing",       2199),
    ("Yoga Mat",              "Sports",          699),
    ("Dumbbells Set",         "Sports",         1499),
    ("Protein Powder",        "Health",          849),
    ("Vitamin C Tablets",     "Health",          249),
    ("Face Wash",             "Beauty",          349),
    ("Moisturiser SPF50",     "Beauty",          599),
    ("Coffee Maker",          "Kitchen",        1999),
    ("Air Fryer",             "Kitchen",        3199),
    ("Water Bottle",          "Kitchen",         299),
]

CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad",
    "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Surat",
]

PAYMENT_METHODS = ["Credit Card", "Debit Card", "UPI", "Net Banking", "Cash on Delivery"]

CUSTOMER_IDS = [f"CUST{str(i).zfill(4)}" for i in range(1, 301)]


def seasonal_multiplier(month: int) -> float:
    """Rough seasonality: festive Oct–Dec peak, Jan dip."""
    seasonality = {1: 0.75, 2: 0.80, 3: 0.90, 4: 0.95,
                   5: 1.00, 6: 0.95, 7: 1.05, 8: 1.10,
                   9: 1.15, 10: 1.40, 11: 1.60, 12: 1.50}
    return seasonality.get(month, 1.0)


def generate_orders(year: int, n_orders: int = 4000) -> pd.DataFrame:
    rows = []
    start = datetime(year, 1, 1)
    end   = datetime(year, 12, 31)
    total_days = (end - start).days

    for order_num in range(1, n_orders + 1):
        # Bias order dates toward seasonal peaks
        day_offset = int(np.random.beta(2, 2) * total_days)
        order_date = start + timedelta(days=day_offset)
        month = order_date.month

        # Apply seasonal weight to decide if this order "survives"
        if random.random() > seasonal_multiplier(month) / 1.6:
            # Resample toward peak months
            peak_day = random.randint(274, 365)  # Oct–Dec
            day_offset = min(peak_day, total_days)
            order_date = start + timedelta(days=day_offset)
            month = order_date.month

        product_name, category, base_price = random.choice(PRODUCTS)
        quantity = random.choices([1, 2, 3, 4, 5], weights=[50, 25, 12, 8, 5])[0]

        # Price varies ±15 %
        unit_price = round(base_price * random.uniform(0.85, 1.15), 2)
        discount   = random.choices([0, 5, 10, 15, 20], weights=[40, 25, 20, 10, 5])[0]
        total_price = round(unit_price * quantity * (1 - discount / 100), 2)
        rating = round(random.choices(
            [1, 2, 3, 4, 5], weights=[3, 7, 20, 40, 30])[0]
            + random.uniform(-0.4, 0.4), 1)
        rating = max(1.0, min(5.0, rating))

        rows.append({
            "order_id":       f"ORD{year}{str(order_num).zfill(5)}",
            "customer_id":    random.choice(CUSTOMER_IDS),
            "order_date":     order_date.strftime("%Y-%m-%d"),
            "product_name":   product_name,
            "category":       category,
            "city":           random.choice(CITIES),
            "quantity":       quantity,
            "unit_price":     unit_price,
            "discount_pct":   discount,
            "total_price":    total_price,
            "payment_method": random.choice(PAYMENT_METHODS),
            "rating":         rating,
            "returned":       random.choices([0, 1], weights=[92, 8])[0],
        })

    df = pd.DataFrame(rows)

    # Inject ~3 % duplicates for cleaning demo
    dup_rows = df.sample(frac=0.03, random_state=1)
    df = pd.concat([df, dup_rows], ignore_index=True)

    # Inject ~2 % missing values in rating and city
    for col in ["rating", "city"]:
        idx = df.sample(frac=0.02, random_state=2).index
        df.loc[idx, col] = np.nan

    return df.sample(frac=1, random_state=42).reset_index(drop=True)


if __name__ == "__main__":
    out_dir = os.path.dirname(__file__)
    for year in [2023, 2024]:
        df = generate_orders(year, n_orders=4000)
        path = os.path.join(out_dir, f"sales_{year}.csv")
        df.to_csv(path, index=False)
        print(f"  ✓  {path}  ({len(df)} rows)")

    print("\nSample data ready.  Upload sales_2023.csv and sales_2024.csv in the app.")
