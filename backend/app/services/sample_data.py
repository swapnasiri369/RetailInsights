import random
from datetime import date, timedelta


PRODUCTS = [
    ("SKU-1001", "Everyday Ceramic Mug", "Home & Living", 18.00, 7.20, 86),
    ("SKU-1002", "Linen Table Runner", "Home & Living", 42.00, 17.50, 34),
    ("SKU-1003", "Canvas Weekender Bag", "Accessories", 68.00, 29.00, 41),
    ("SKU-1004", "Insulated Travel Bottle", "Accessories", 32.00, 12.80, 112),
    ("SKU-1005", "Wireless Desk Lamp", "Electronics", 89.00, 42.00, 26),
    ("SKU-1006", "Bluetooth Speaker Mini", "Electronics", 54.00, 23.50, 53),
    ("SKU-1007", "Botanical Candle Set", "Home & Living", 36.00, 13.00, 74),
    ("SKU-1008", "Organic Cotton Throw", "Home & Living", 96.00, 43.00, 18),
    ("SKU-1009", "Everyday Notebook Trio", "Stationery", 24.00, 8.40, 97),
    ("SKU-1010", "Leather Card Holder", "Accessories", 48.00, 19.00, 31),
    ("SKU-1011", "Ceramic Planter Pair", "Home & Living", 58.00, 24.00, 28),
    ("SKU-1012", "Wireless Charging Pad", "Electronics", 39.00, 15.50, 62),
]

CUSTOMERS = [
    ("Ava", "Thompson", "ava.thompson@example.com", "+1 212 555 0101", "Brooklyn", "NY"),
    ("Noah", "Williams", "noah.williams@example.com", "+1 415 555 0102", "San Francisco", "CA"),
    ("Mia", "Chen", "mia.chen@example.com", "+1 206 555 0103", "Seattle", "WA"),
    ("Liam", "Patel", "liam.patel@example.com", "+1 312 555 0104", "Chicago", "IL"),
    ("Isabella", "Garcia", "isabella.garcia@example.com", "+1 512 555 0105", "Austin", "TX"),
    ("Ethan", "Kim", "ethan.kim@example.com", "+1 617 555 0106", "Boston", "MA"),
    ("Sophia", "Martinez", "sophia.martinez@example.com", "+1 305 555 0107", "Miami", "FL"),
    ("Lucas", "Brown", "lucas.brown@example.com", "+1 303 555 0108", "Denver", "CO"),
    ("Amelia", "Davis", "amelia.davis@example.com", "+1 404 555 0109", "Atlanta", "GA"),
    ("James", "Wilson", "james.wilson@example.com", "+1 503 555 0110", "Portland", "OR"),
    ("Harper", "Anderson", "harper.anderson@example.com", "+1 212 555 0111", "New York", "NY"),
    ("Benjamin", "Taylor", "benjamin.taylor@example.com", "+1 702 555 0112", "Las Vegas", "NV"),
    ("Evelyn", "Thomas", "evelyn.thomas@example.com", "+1 919 555 0113", "Raleigh", "NC"),
    ("Henry", "Moore", "henry.moore@example.com", "+1 801 555 0114", "Salt Lake City", "UT"),
    ("Luna", "Jackson", "luna.jackson@example.com", "+1 215 555 0115", "Philadelphia", "PA"),
    ("Alexander", "White", "alexander.white@example.com", "+1 614 555 0116", "Columbus", "OH"),
    ("Ella", "Harris", "ella.harris@example.com", "+1 619 555 0117", "San Diego", "CA"),
    ("Daniel", "Martin", "daniel.martin@example.com", "+1 615 555 0118", "Nashville", "TN"),
    ("Grace", "Thompson", "grace.thompson@example.com", "+1 202 555 0119", "Washington", "DC"),
    ("Owen", "Lee", "owen.lee@example.com", "+1 504 555 0120", "New Orleans", "LA"),
]


def seed_database(connection, order_count=180, seed=42):
    now = date.today()
    randomizer = random.Random(seed)
    connection.executemany(
        """INSERT INTO products (sku, name, category, price, cost, stock, reorder_level)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        [(*product, 10) for product in PRODUCTS],
    )
    connection.executemany(
        """INSERT INTO customers
           (first_name, last_name, email, phone, city, state, joined_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        [(*customer, (now - timedelta(days=randomizer.randint(0, 364))).isoformat())
         for customer in CUSTOMERS],
    )
    product_rows = connection.execute(
        "SELECT id, name, price, cost FROM products ORDER BY id"
    ).fetchall()
    for order_index in range(order_count):
        customer_id = randomizer.randint(1, len(CUSTOMERS))
        order_date = now - timedelta(days=randomizer.randint(0, 364))
        status = "cancelled" if order_index % 29 == 0 else (
            "pending" if order_index % 17 == 0 else "completed"
        )
        cursor = connection.execute(
            "INSERT INTO sales (customer_id, order_date, status) VALUES (?, ?, ?)",
            (customer_id, order_date.isoformat(), status),
        )
        selected_products = randomizer.sample(product_rows, randomizer.randint(1, 4))
        for product in selected_products:
            quantity = randomizer.randint(1, 3)
            connection.execute(
                """INSERT INTO sale_items
                   (sale_id, product_id, product_name, quantity, unit_price, unit_cost)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    cursor.lastrowid,
                    product["id"],
                    product["name"],
                    quantity,
                    product["price"],
                    product["cost"],
                ),
            )
