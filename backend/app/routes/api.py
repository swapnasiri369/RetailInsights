from datetime import date, timedelta

from flask import Blueprint, jsonify, request

from ..database import get_db
from ..schemas.validation import (
    ValidationError,
    email_address,
    integer,
    iso_date,
    number,
    optional_text,
    required_text,
)
from ..services import retail_service


api = Blueprint("api", __name__)
MAX_REPORT_DAYS = 3660


def _payload():
    if not request.is_json:
        raise ValidationError("Request body must be JSON.")
    payload = request.get_json()
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")
    return payload


def _date_range_params(require_both=False):
    start_value = request.args.get("start_date")
    end_value = request.args.get("end_date")
    if require_both and (not start_value or not end_value):
        raise ValidationError("start_date and end_date are required.")
    end = iso_date(end_value, "end_date") if end_value else date.today().isoformat()
    start = iso_date(start_value, "start_date") if start_value else (
        (date.fromisoformat(end) - timedelta(days=29)).isoformat()
    )
    start_day = date.fromisoformat(start)
    end_day = date.fromisoformat(end)
    if start_day > end_day:
        raise ValidationError("start_date must be on or before end_date.")
    if (end_day - start_day).days + 1 > MAX_REPORT_DAYS:
        raise ValidationError(f"Date range cannot exceed {MAX_REPORT_DAYS} days.")
    return start, end


def _product_values(payload):
    values = {
        "sku": required_text(payload, "sku", maximum=60),
        "name": required_text(payload, "name", maximum=120),
        "category": required_text(payload, "category", maximum=80),
        "description": optional_text(payload, "description", 1000),
        "price": number(payload, "price"),
        "cost": number(payload, "cost"),
        "stock": integer(payload, "stock"),
        "reorder_level": integer(payload, "reorder_level", 0)
        if "reorder_level" in payload else 10,
    }
    if values["cost"] > values["price"]:
        raise ValidationError("Cost cannot be greater than price.")
    return values


def _customer_values(payload):
    return {
        "first_name": required_text(payload, "first_name", maximum=80),
        "last_name": required_text(payload, "last_name", maximum=80),
        "email": email_address(required_text(payload, "email")),
        "phone": optional_text(payload, "phone", 40),
        "city": optional_text(payload, "city", 100),
        "state": optional_text(payload, "state", 100),
    }


@api.errorhandler(ValidationError)
def handle_validation_error(error):
    return jsonify({"error": str(error)}), 400


@api.get("/health")
def health():
    get_db().execute("SELECT 1")
    return jsonify({"status": "ok", "service": "RetailInsights API"})


@api.get("/dashboard")
def dashboard():
    try:
        start, end = _date_range_params()
        return jsonify(retail_service.dashboard(start, end))
    except ValidationError as error:
        return jsonify({"error": str(error)}), 400


@api.get("/products")
def products():
    search = request.args.get("search", "").strip()[:100]
    category = request.args.get("category")
    if category == "all":
        category = None
    data = retail_service.list_products(search, category)
    categories = [
        row["category"] for row in get_db().execute(
            "SELECT DISTINCT category FROM products ORDER BY category"
        )
    ]
    return jsonify({"items": data, "categories": categories, "count": len(data)})


@api.post("/products")
def create_product():
    values = _product_values(_payload())
    connection = get_db()
    cursor = connection.execute(
        """INSERT INTO products
           (sku, name, category, description, price, cost, stock, reorder_level)
           VALUES (:sku, :name, :category, :description, :price, :cost, :stock, :reorder_level)""",
        values,
    )
    connection.commit()
    product = connection.execute(
        "SELECT * FROM products WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()
    return jsonify(dict(product)), 201


@api.put("/products/<int:product_id>")
def update_product(product_id):
    values = _product_values(_payload())
    connection = get_db()
    cursor = connection.execute(
        """UPDATE products SET sku=:sku, name=:name, category=:category,
           description=:description, price=:price, cost=:cost, stock=:stock,
           reorder_level=:reorder_level, updated_at=CURRENT_TIMESTAMP WHERE id=:id""",
        {**values, "id": product_id},
    )
    if cursor.rowcount == 0:
        return jsonify({"error": "Product not found."}), 404
    connection.commit()
    return jsonify(dict(connection.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()))


@api.delete("/products/<int:product_id>")
def delete_product(product_id):
    connection = get_db()
    cursor = connection.execute("DELETE FROM products WHERE id = ?", (product_id,))
    if cursor.rowcount == 0:
        return jsonify({"error": "Product not found."}), 404
    connection.commit()
    return jsonify({"message": "Product deleted."})


@api.get("/customers")
def customers():
    search = request.args.get("search", "").strip()[:100]
    items = retail_service.list_customers(search)
    return jsonify({"items": items, "count": len(items)})


@api.post("/customers")
def create_customer():
    values = _customer_values(_payload())
    connection = get_db()
    cursor = connection.execute(
        """INSERT INTO customers (first_name, last_name, email, phone, city, state)
           VALUES (:first_name, :last_name, :email, :phone, :city, :state)""",
        values,
    )
    connection.commit()
    return jsonify(dict(connection.execute(
        "SELECT * FROM customers WHERE id = ?", (cursor.lastrowid,)
    ).fetchone())), 201


@api.put("/customers/<int:customer_id>")
def update_customer(customer_id):
    values = _customer_values(_payload())
    connection = get_db()
    cursor = connection.execute(
        """UPDATE customers SET first_name=:first_name, last_name=:last_name,
           email=:email, phone=:phone, city=:city, state=:state WHERE id=:id""",
        {**values, "id": customer_id},
    )
    if cursor.rowcount == 0:
        return jsonify({"error": "Customer not found."}), 404
    connection.commit()
    return jsonify(dict(connection.execute(
        "SELECT * FROM customers WHERE id = ?", (customer_id,)
    ).fetchone()))


@api.delete("/customers/<int:customer_id>")
def delete_customer(customer_id):
    connection = get_db()
    cursor = connection.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
    if cursor.rowcount == 0:
        return jsonify({"error": "Customer not found."}), 404
    connection.commit()
    return jsonify({"message": "Customer deleted."})


@api.get("/sales")
def sales():
    try:
        start, end = _date_range_params()
        status = request.args.get("status")
        if status and status not in {"all", "completed", "pending", "cancelled"}:
            raise ValidationError("status must be completed, pending, cancelled, or all.")
        items = retail_service.list_sales(
            start, end, status, request.args.get("search", "").strip()[:100]
        )
        return jsonify({"items": items, "count": len(items)})
    except ValidationError as error:
        return jsonify({"error": str(error)}), 400


@api.post("/sales")
def create_sale():
    payload = _payload()
    customer_id = payload.get("customer_id")
    if customer_id is not None:
        customer_id = integer({"customer_id": customer_id}, "customer_id", 1)
    order_date = iso_date(payload.get("order_date", date.today().isoformat()), "order_date")
    raw_items = payload.get("items")
    if not isinstance(raw_items, list) or not raw_items:
        raise ValidationError("At least one sale item is required.")
    if len(raw_items) > 50:
        raise ValidationError("A sale cannot contain more than 50 line items.")
    items = []
    for item in raw_items:
        if not isinstance(item, dict):
            raise ValidationError("Each sale item must be an object.")
        items.append({
            "product_id": integer(item, "product_id", 1),
            "quantity": integer(item, "quantity", 1),
        })
    try:
        sale_id = retail_service.create_sale(customer_id, order_date, items)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"id": sale_id, "message": "Sale recorded."}), 201


@api.patch("/sales/<int:sale_id>")
def update_sale_status(sale_id):
    status = _payload().get("status")
    if status not in {"completed", "pending", "cancelled"}:
        raise ValidationError("status must be completed, pending, or cancelled.")
    try:
        if not retail_service.set_sale_status(sale_id, status):
            return jsonify({"error": "Sale not found."}), 404
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"id": sale_id, "status": status})


@api.get("/reports/sales")
def sales_report():
    try:
        start, end = _date_range_params(require_both=True)
        return jsonify({
            "period": {"start_date": start, "end_date": end},
            "sales": retail_service.list_sales(start, end, "all"),
        })
    except ValidationError as error:
        return jsonify({"error": str(error)}), 400
