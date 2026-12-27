# API Documentation

Base URL in development: `http://127.0.0.1:5000/api`. All successful responses are JSON. Error responses use `{"error":"..."}`. Dates use `YYYY-MM-DD`; invalid input returns HTTP 400, duplicate unique fields return 409, and missing resources return 404.

## Health and dashboard

### `GET /health`

Returns `{"status":"ok","service":"RetailInsights API"}`.

### `GET /dashboard`

Optional query parameters: `start_date`, `end_date`. If omitted, the range defaults to the most recent 30 calendar days through today. The inclusive period is capped at 3,660 days.

```json
{
  "period": {"start_date": "2026-12-01", "end_date": "2026-12-27"},
  "summary": {
    "revenue": 8214.5, "profit": 3792.6, "orders": 44, "customers": 20,
    "new_customers": 2, "average_order_value": 186.69,
    "changes": {"revenue": 12.4, "profit": 8.2, "orders": -3.1}
  },
  "sales_trend": [{"day": "2026-12-01", "revenue": 180, "profit": 80, "orders": 1}],
  "categories": [{"name": "Accessories", "value": 1400}],
  "top_products": [{"name": "Canvas Weekender Bag", "units": 8, "revenue": 544}],
  "recent_sales": [{"id": 4, "order_date": "2026-12-27", "status": "completed", "customer_name": "Ava Thompson", "total": 86}]
}
```

The trend includes a point for every date, including dates with no sales. Revenue and profit exclude cancelled orders.

## Products

- `GET /products?search=lamp&category=Electronics` — search SKU, name, or category; returns `{items, categories, count}`. Category may be omitted.
- `POST /products` — create a product. Required JSON: `sku`, `name`, `category`, `price`, `cost`, `stock`; optional `description`, `reorder_level`.
- `PUT /products/{id}` — replace the editable product fields with the same JSON shape.
- `DELETE /products/{id}` — remove catalog record; existing order lines retain their snapshots.

Numeric fields must be finite and nonnegative integers/amounts as appropriate. `cost` cannot exceed `price`. SKU is unique.

## Customers

- `GET /customers?search=brooklyn` — search first/last name, email, or city; response `{items, count}`. Items include lifetime `orders` and `spend`.
- `POST /customers` — create using required `first_name`, `last_name`, `email`; optional `phone`, `city`, `state`.
- `PUT /customers/{id}` — update those fields.
- `DELETE /customers/{id}` — remove the profile; existing sales are retained as guest orders.

Emails are validated and unique without case sensitivity.

## Sales and reports

- `GET /sales?start_date=2026-12-01&end_date=2026-12-27&status=completed&search=ava` — returns up to 500 matching orders and line items. Status accepts `completed`, `pending`, `cancelled`, or `all`.
- `POST /sales` — record a completed order:

```json
{
  "customer_id": 1,
  "order_date": "2026-12-27",
  "items": [{"product_id": 3, "quantity": 2}]
}
```

`customer_id` is optional/null. At least one item is required. The API checks available stock, snapshots current product prices/costs, and deducts inventory atomically. Insufficient stock or an unknown product/customer returns 400 without a partial order.

- `PATCH /sales/{id}` — JSON `{"status":"cancelled"}` (or `completed`/`pending`). Cancellation restores deducted stock once; cancelled orders cannot be reopened.
- `GET /reports/sales?start_date=2026-12-01&end_date=2026-12-27` — date-wise report with the same sale record shape.

## CORS

`CORS_ORIGIN` controls the allowed browser origin; default is `http://localhost:5173`. The Vite development proxy uses the local Flask server at `http://127.0.0.1:5000`.
