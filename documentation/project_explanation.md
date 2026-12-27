# Project Explanation

RetailInsights is a portfolio-ready example of a small retailer's daily operating dashboard. It brings inventory, customer relationships, sales operations, and business performance into one responsive web application.

## Problem

Small teams can have product and customer records while still lacking a clear, up-to-date view of revenue, gross profit, order volume, and best-performing categories. The project connects operational records to transparent, date-filterable analytics.

## Main workflows

1. Review revenue, profit, average order value, and orders for a chosen date range.
2. Compare daily sales and profit, inspect category mix, top products, and recent orders.
3. Search, add, edit, or remove products and customers.
4. Record an order with one or more products and optionally attach a customer.
5. Monitor order status, cancel an order with inventory returned, and export a date-wise CSV.

## Business rules

- Order totals are calculated from line-item quantity and price snapshots.
- Gross profit uses the cost snapshot recorded at sale time.
- Cancelled orders are excluded from dashboard revenue, gross profit, and order totals.
- A sale checks and deducts stock inside a database transaction. Cancellation returns stock at most once.
- Product/customer deletion preserves prior sales, using name/price/cost snapshots and nullable foreign keys.
- Product prices/costs and customer emails are validated by the API, not only by the browser.

## Scope and next steps

This is a single-store demonstration app with local SQLite persistence and no authentication or multi-tenant access controls. For production use, add authorization, audit trails, a managed database, backups, migrations, deployment secrets, and pagination/observability appropriate to expected traffic.
