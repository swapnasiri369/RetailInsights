# Architecture

## Runtime topology

```text
Browser
  React 18 + Vite (localhost:5173)
       | fetch /api/*; Vite dev proxy
       v
  Flask REST API (localhost:5000)
       | parameterized SQL via sqlite3
       v
  SQLite (database/retail_insights.db)
```

The frontend calls the same-origin `/api` path. During development Vite proxies it to Flask, avoiding browser CORS issues. The backend also returns a configurable `Access-Control-Allow-Origin` header for deployments where the frontend and API use separate origins.

## Backend

- `backend/app/main.py` creates and runs the Flask application.
- `backend/app/__init__.py` registers the API blueprint, JSON error handling, CORS headers, and database initialization.
- `backend/app/routes/api.py` handles HTTP parsing, request validation, status codes, and response serialization.
- `backend/app/schemas/validation.py` centralizes validation for text, dates, numbers, integers, and email addresses.
- `backend/app/services/retail_service.py` contains retail queries, date-range analytics, and inventory-aware sale operations.
- `backend/app/services/sample_data.py` seeds the first database with deterministic sample entities.
- `backend/app/database.py` manages a request-scoped SQLite connection and applies the SQL schema.

SQLite foreign keys are enabled for each connection. Writes use parameterized statements. Sale creation and status transitions use an immediate transaction so stock checks and inventory changes cannot interleave with another writer.

## Frontend

The Vite entry point is `frontend/src/main.jsx`; `App.jsx` owns the navigation and date range. The dashboard, product, customer, and sales screens live under `src/pages/`. Reusable modal and KPI components live under `src/components/`; `src/services/api.js` handles JSON requests and `src/utils/format.js` centralizes date and currency formatting. Recharts renders responsive interactive charts.

## Data flow

1. The dashboard requests summary, daily trend, category, product, and recent order aggregates for the chosen date range.
2. Product and customer pages call their respective collection endpoints and submit validated create/update/delete operations.
3. The sales page loads orders and catalog data. Recording an order validates stock inside a SQLite transaction, snapshots each item's name and price, stores line items, and deducts stock.
4. Cancelling a sale restores stock only when that sale had deducted it; repeated cancellation cannot restock twice.

## Configuration and startup

Copy `.env.example` to `.env` in the project root if custom settings are required. The database defaults to `database/retail_insights.db`. The application creates the schema and seeds demo data automatically when that database has no products. See the root [README](../README.md) for commands.
