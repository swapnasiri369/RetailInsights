"""Generate reproducible CSV files for the RetailInsights demo dataset."""

import csv
import random
import sys
from datetime import date, timedelta
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from app.services.sample_data import CUSTOMERS, PRODUCTS


def write_csv(path, fields, records):
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def generate(output_dir=None, order_count=180, seed=42):
    target = Path(output_dir) if output_dir else Path(__file__).resolve().parent / "generated"
    target.mkdir(parents=True, exist_ok=True)
    randomizer = random.Random(seed)
    product_records = [
        dict(zip(("sku", "name", "category", "price", "cost", "stock"),
                 (*product,)))
        for product in PRODUCTS
    ]
    customer_records = [
        dict(zip(
            ("first_name", "last_name", "email", "phone", "city", "state", "joined_at"),
            (*customer, (date.today() - timedelta(days=randomizer.randint(0, 364))).isoformat()),
        ))
        for customer in CUSTOMERS
    ]
    products_by_id = {index + 1: product for index, product in enumerate(PRODUCTS)}
    sales = []
    sale_items = []
    today = date.today()
    for sale_id in range(1, order_count + 1):
        customer_id = randomizer.randint(1, len(CUSTOMERS))
        order_day = today - timedelta(days=randomizer.randint(0, 364))
        status = "cancelled" if sale_id % 29 == 1 else (
            "pending" if sale_id % 17 == 1 else "completed"
        )
        sales.append({
            "id": sale_id,
            "customer_id": customer_id,
            "order_date": order_day.isoformat(),
            "status": status,
        })
        for product_id in randomizer.sample(
            list(products_by_id), randomizer.randint(1, 4)
        ):
            sku, name, _category, price, cost, _stock = products_by_id[product_id]
            sale_items.append({
                "sale_id": sale_id,
                "product_id": product_id,
                "product_name": name,
                "quantity": randomizer.randint(1, 3),
                "unit_price": f"{price:.2f}",
                "unit_cost": f"{cost:.2f}",
            })

    write_csv(target / "products.csv",
              ("sku", "name", "category", "price", "cost", "stock"), product_records)
    write_csv(target / "customers.csv",
              ("first_name", "last_name", "email", "phone", "city", "state", "joined_at"),
              customer_records)
    write_csv(target / "sales.csv", ("id", "customer_id", "order_date", "status"), sales)
    write_csv(target / "sale_items.csv",
              ("sale_id", "product_id", "product_name", "quantity", "unit_price", "unit_cost"),
              sale_items)
    return target


if __name__ == "__main__":
    destination = generate()
    print(f"Generated reproducible demo CSV files in {destination}")
