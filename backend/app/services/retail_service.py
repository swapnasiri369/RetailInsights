from datetime import date, timedelta

from ..database import get_db


def _date_range(start_date=None, end_date=None):
    today = date.today()
    end = end_date or today.isoformat()
    end_day = date.fromisoformat(end)
    start = start_date or (end_day - timedelta(days=29)).isoformat()
    return start, end


def _sales_totals(start, end):
    return get_db().execute(
        """SELECT COUNT(DISTINCT s.id) AS orders,
                  COALESCE(SUM(si.quantity * si.unit_price), 0) AS revenue,
                  COALESCE(SUM(si.quantity * (si.unit_price - si.unit_cost)), 0) AS profit
           FROM sales s LEFT JOIN sale_items si ON si.sale_id = s.id
           WHERE s.status != 'cancelled' AND s.order_date BETWEEN ? AND ?""",
        (start, end),
    ).fetchone()


def dashboard(start_date=None, end_date=None):
    start, end = _date_range(start_date, end_date)
    start_day = date.fromisoformat(start)
    end_day = date.fromisoformat(end)
    days = max((end_day - start_day).days + 1, 1)
    previous_end = start_day - timedelta(days=1)
    previous_start = previous_end - timedelta(days=days - 1)
    totals = _sales_totals(start, end)
    previous = _sales_totals(previous_start.isoformat(), previous_end.isoformat())
    db = get_db()

    daily = db.execute(
        """SELECT s.order_date AS day,
                  COALESCE(SUM(si.quantity * si.unit_price), 0) AS revenue,
                  COALESCE(SUM(si.quantity * (si.unit_price - si.unit_cost)), 0) AS profit,
                  COUNT(DISTINCT s.id) AS orders
           FROM sales s LEFT JOIN sale_items si ON si.sale_id = s.id
           WHERE s.status != 'cancelled' AND s.order_date BETWEEN ? AND ?
           GROUP BY s.order_date ORDER BY s.order_date""",
        (start, end),
    ).fetchall()
    daily_by_date = {row["day"]: dict(row) for row in daily}
    trend = []
    for offset in range(days):
        day = (start_day + timedelta(days=offset)).isoformat()
        trend.append(daily_by_date.get(day, {
            "day": day, "revenue": 0, "profit": 0, "orders": 0
        }))

    top_products = db.execute(
        """SELECT si.product_name AS name, SUM(si.quantity) AS units,
                  SUM(si.quantity * si.unit_price) AS revenue
           FROM sale_items si JOIN sales s ON s.id = si.sale_id
           WHERE s.status != 'cancelled' AND s.order_date BETWEEN ? AND ?
           GROUP BY si.product_name ORDER BY revenue DESC LIMIT 5""",
        (start, end),
    ).fetchall()
    categories = db.execute(
        """SELECT p.category AS name, SUM(si.quantity * si.unit_price) AS value
           FROM sale_items si JOIN sales s ON s.id = si.sale_id
           LEFT JOIN products p ON p.id = si.product_id
           WHERE s.status != 'cancelled' AND s.order_date BETWEEN ? AND ?
           GROUP BY p.category ORDER BY value DESC""",
        (start, end),
    ).fetchall()
    recent_sales = db.execute(
        """SELECT s.id, s.order_date, s.status,
                  TRIM(COALESCE(c.first_name, '') || ' ' || COALESCE(c.last_name, ''))
                    AS customer_name,
                  COALESCE(SUM(si.quantity * si.unit_price), 0) AS total
           FROM sales s LEFT JOIN customers c ON c.id = s.customer_id
           LEFT JOIN sale_items si ON si.sale_id = s.id
           GROUP BY s.id ORDER BY s.order_date DESC, s.id DESC LIMIT 6"""
    ).fetchall()
    customer_stats = db.execute(
        """SELECT COUNT(*) AS total,
                  SUM(CASE WHEN joined_at BETWEEN ? AND ? THEN 1 ELSE 0 END) AS new
           FROM customers""",
        (start, end),
    ).fetchone()

    def change(current, prior):
        if not prior:
            return 100.0 if current else 0.0
        return round((current - prior) / prior * 100, 1)

    return {
        "period": {"start_date": start, "end_date": end},
        "summary": {
            "revenue": round(totals["revenue"], 2),
            "profit": round(totals["profit"], 2),
            "orders": totals["orders"],
            "customers": customer_stats["total"],
            "new_customers": customer_stats["new"] or 0,
            "average_order_value": round(totals["revenue"] / totals["orders"], 2)
            if totals["orders"] else 0,
            "changes": {
                "revenue": change(totals["revenue"], previous["revenue"]),
                "profit": change(totals["profit"], previous["profit"]),
                "orders": change(totals["orders"], previous["orders"]),
            },
        },
        "sales_trend": trend,
        "top_products": [dict(row) for row in top_products],
        "categories": [dict(row) for row in categories],
        "recent_sales": [dict(row) for row in recent_sales],
    }


def list_products(search="", category=None, limit=500):
    filters = []
    params = []
    if search:
        term = f"%{search}%"
        filters.append("(p.name LIKE ? OR p.sku LIKE ? OR p.category LIKE ?)")
        params.extend([term, term, term])
    if category:
        filters.append("p.category = ?")
        params.append(category)
    where = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = get_db().execute(
        f"""SELECT p.*,
                   COALESCE(SUM(CASE WHEN s.status != 'cancelled'
                     THEN si.quantity ELSE 0 END), 0) AS units_sold
            FROM products p
            LEFT JOIN sale_items si ON si.product_id = p.id
            LEFT JOIN sales s ON s.id = si.sale_id
            {where}
            GROUP BY p.id ORDER BY p.name LIMIT ?""",
        [*params, limit],
    )
    return [dict(row) for row in rows]


def list_customers(search="", limit=500):
    term = f"%{search}%"
    rows = get_db().execute(
        """SELECT c.*,
                  COUNT(DISTINCT CASE WHEN s.status != 'cancelled' THEN s.id END) AS orders,
                  COALESCE(SUM(CASE WHEN s.status != 'cancelled'
                    THEN si.quantity * si.unit_price ELSE 0 END), 0) AS spend
           FROM customers c
           LEFT JOIN sales s ON s.customer_id = c.id
           LEFT JOIN sale_items si ON si.sale_id = s.id
           WHERE (? = '' OR c.first_name LIKE ? OR c.last_name LIKE ?
                  OR c.email LIKE ? OR c.city LIKE ?)
           GROUP BY c.id ORDER BY c.joined_at DESC, c.id DESC LIMIT ?""",
        (search, term, term, term, term, limit),
    )
    return [dict(row) for row in rows]


def list_sales(start_date=None, end_date=None, status=None, search=""):
    start, end = _date_range(start_date, end_date)
    params = [start, end]
    status_filter = ""
    if status and status != "all":
        status_filter = " AND s.status = ?"
        params.append(status)
    search_filter = ""
    if search:
        term = f"%{search}%"
        search_filter = """ AND (CAST(s.id AS TEXT) LIKE ?
                               OR c.first_name LIKE ? OR c.last_name LIKE ?
                               OR c.email LIKE ?)"""
        params.extend([term, term, term, term])
    rows = get_db().execute(
        f"""SELECT s.id, s.order_date, s.status, s.customer_id,
                   TRIM(COALESCE(c.first_name, '') || ' ' || COALESCE(c.last_name, ''))
                     AS customer_name,
                   c.email AS customer_email,
                   COALESCE(SUM(si.quantity * si.unit_price), 0) AS total,
                   COALESCE(SUM(si.quantity * (si.unit_price - si.unit_cost)), 0) AS profit,
                   COALESCE(SUM(si.quantity), 0) AS units
            FROM sales s LEFT JOIN customers c ON c.id = s.customer_id
            LEFT JOIN sale_items si ON si.sale_id = s.id
            WHERE s.order_date BETWEEN ? AND ?{status_filter}{search_filter}
            GROUP BY s.id ORDER BY s.order_date DESC, s.id DESC LIMIT 500""",
        params,
    ).fetchall()
    sales = [dict(row) for row in rows]
    for sale in sales:
        sale["items"] = [
            dict(row) for row in get_db().execute(
                """SELECT product_name, quantity, unit_price
                   FROM sale_items WHERE sale_id = ?""",
                (sale["id"],),
            )
        ]
    return sales


def create_sale(customer_id, order_date, items):
    connection = get_db()
    quantities = {}
    for item in items:
        quantities[item["product_id"]] = quantities.get(item["product_id"], 0) + item["quantity"]
    connection.execute("BEGIN IMMEDIATE")
    try:
        products = {}
        for product_id, quantity in quantities.items():
            product = connection.execute(
                "SELECT id, name, price, cost, stock FROM products WHERE id = ?",
                (product_id,),
            ).fetchone()
            if product is None:
                raise ValueError(f"Product {product_id} was not found.")
            if product["stock"] < quantity:
                raise ValueError(f"Not enough stock for {product['name']}.")
            products[product_id] = product
        if customer_id is not None and connection.execute(
            "SELECT 1 FROM customers WHERE id = ?", (customer_id,)
        ).fetchone() is None:
            raise ValueError("The selected customer was not found.")

        cursor = connection.execute(
            """INSERT INTO sales (customer_id, order_date, status, inventory_deducted)
               VALUES (?, ?, 'completed', 1)""",
            (customer_id, order_date),
        )
        sale_id = cursor.lastrowid
        for item in items:
            product = products[item["product_id"]]
            connection.execute(
                """INSERT INTO sale_items
                   (sale_id, product_id, product_name, quantity, unit_price, unit_cost)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (sale_id, item["product_id"], product["name"], item["quantity"],
                 product["price"], product["cost"]),
            )
        for product_id, quantity in quantities.items():
            connection.execute(
                "UPDATE products SET stock = stock - ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (quantity, product_id),
            )
        connection.commit()
        return sale_id
    except Exception:
        connection.rollback()
        raise


def set_sale_status(sale_id, status):
    connection = get_db()
    connection.execute("BEGIN IMMEDIATE")
    try:
        sale = connection.execute(
            "SELECT status, inventory_deducted FROM sales WHERE id = ?", (sale_id,)
        ).fetchone()
        if sale is None:
            connection.rollback()
            return False
        if sale["status"] == "cancelled" and status != "cancelled":
            raise ValueError("Cancelled sales cannot be reopened.")
        if status == "completed" and sale["status"] != "completed" and not sale["inventory_deducted"]:
            items = connection.execute(
                """SELECT product_id, SUM(quantity) AS quantity
                   FROM sale_items WHERE sale_id = ? GROUP BY product_id""",
                (sale_id,),
            ).fetchall()
            for item in items:
                if item["product_id"] is None:
                    continue
                product = connection.execute(
                    "SELECT name, stock FROM products WHERE id = ?", (item["product_id"],)
                ).fetchone()
                if product is None or product["stock"] < item["quantity"]:
                    raise ValueError("Not enough stock to complete this sale.")
            for item in items:
                if item["product_id"] is not None:
                    connection.execute(
                        "UPDATE products SET stock = stock - ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (item["quantity"], item["product_id"]),
                    )
            connection.execute(
                "UPDATE sales SET inventory_deducted = 1 WHERE id = ?", (sale_id,)
            )
        if status == "cancelled" and sale["inventory_deducted"]:
            for item in connection.execute(
                "SELECT product_id, quantity FROM sale_items WHERE sale_id = ?", (sale_id,)
            ):
                if item["product_id"] is not None:
                    connection.execute(
                        "UPDATE products SET stock = stock + ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (item["quantity"], item["product_id"]),
                    )
            connection.execute(
                "UPDATE sales SET inventory_deducted = 0 WHERE id = ?", (sale_id,)
            )
        connection.execute("UPDATE sales SET status = ? WHERE id = ?", (status, sale_id))
        connection.commit()
        return True
    except Exception:
        connection.rollback()
        raise
