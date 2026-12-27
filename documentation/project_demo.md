# Project Demo

## Before presenting

1. Start Flask and Vite using the root README instructions.
2. Open the dashboard and set a date range that includes recent activity (the seeded dataset spans the last year).
3. Confirm KPI cards, the revenue/profit chart, category mix, top products, and recent orders load.

## Suggested walkthrough

1. Change the dashboard date range and point out that the KPI totals and chart series are API/database aggregates.
2. Open **Products**, search by product name or SKU, filter by category, edit a stock level, and add a product.
3. Open **Customers**, search by city/email, add a customer, and review purchase count and lifetime spend.
4. Open **Sales & orders**, set report dates, record a sale with a customer and multiple line items, then show the updated order and stock.
5. Cancel that order and show that it is excluded from net sales and inventory returns only once.
6. Export the sales report to CSV and open the downloaded file.
7. Mention the `backend` pytest suite and database/API docs as evidence of validation and data integrity.

## Demo data

The app seeds fictional sample records automatically in a new SQLite database. To recreate a clean demo, stop the app and remove only `database/retail_insights.db`; the next start recreates it. The standalone CSV generator writes to `datasets/generated/`.

## Limitations to disclose

The demo is single-store, local SQLite, and has no authentication or payment integration. It is not intended to process real customer data without production security, privacy, and operational work.
