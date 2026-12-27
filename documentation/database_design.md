# Database Design

RetailInsights uses SQLite so a local demo needs no separate database server. The authoritative DDL is [schema.sql](../database/schema.sql).

## Entity relationships

```text
customers 1 ─── * sales 1 ─── * sale_items * ─── 0..1 products
```

- A customer may have many orders. Deleting a customer keeps the order and sets its `customer_id` to `NULL`.
- A sale has one or more item rows. Deleting a sale cascades to its items.
- A product can appear in many order lines. Deleting a product keeps historical line values and sets the item's `product_id` to `NULL`.

## Tables

- **products**: unique SKU, category, current price/cost, stock, and reorder threshold.
- **customers**: contact details, city/state, and join date. Email uniqueness is case-insensitive.
- **sales**: order date, customer, workflow status, and whether inventory was deducted.
- **sale_items**: quantity and price/cost snapshots, with a product-name snapshot so reports remain meaningful when a product is renamed or deleted.

Revenue and profit are derived from line items rather than duplicated on the order. Revenue is `SUM(quantity * unit_price)`; gross profit is `SUM(quantity * (unit_price - unit_cost))`. Cancelled orders are excluded from dashboard totals.

## Constraints and indexes

The schema checks nonnegative prices/costs/stock, positive line quantities, valid statuses, and the inventory flag. SKU and customer email are unique. Foreign-key enforcement is activated per connection. Indexes support date-range sales, customer history, sale-line joins, and category filters.

## Local lifecycle

At startup, Flask applies the idempotent schema and seeds sample data only when the product table is empty. The generated SQLite database is intentionally git-ignored; remove it only when a fresh demo database is wanted. The app does not automatically delete or reset user data.
