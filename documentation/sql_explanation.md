# SQL Explanation

The schema uses four normalized tables: products, customers, sales, and sale_items. `sales` stores an order's date/status/customer; `sale_items` stores the purchased units and immutable unit price/cost snapshots.

## Measures

For each line, revenue is `quantity * unit_price`. Gross profit is `quantity * (unit_price - unit_cost)`. Summing these measures produces date-range metrics without maintaining duplicate order-total values that might drift from the lines.

## Date trend

```sql
SELECT s.order_date,
       SUM(si.quantity * si.unit_price) AS revenue,
       SUM(si.quantity * (si.unit_price - si.unit_cost)) AS profit,
       COUNT(DISTINCT s.id) AS orders
FROM sales s
JOIN sale_items si ON si.sale_id = s.id
WHERE s.status != 'cancelled'
  AND s.order_date BETWEEN :start_date AND :end_date
GROUP BY s.order_date
ORDER BY s.order_date;
```

`:start_date` and `:end_date` are bound parameters. `COUNT(DISTINCT s.id)` counts orders rather than line items; the application fills dates without orders with zeros for chart display.

## Customer and product queries

The customer list left-joins orders and lines so customers with no purchases remain visible. Conditional sums exclude cancelled sales. The best-product query groups immutable product-name snapshots, sums units/revenue, and sorts descending by revenue.

## Indexes and safety

Indexes cover sales dates, customer IDs, sale-line sale/product IDs, and product category. API queries bind user values using SQLite placeholders; only fixed SQL fragments are composed for optional filters. Foreign keys and `CHECK` constraints provide database-level integrity in addition to API validation. See [analytics_queries.sql](../database/analytics_queries.sql) for executable examples.
