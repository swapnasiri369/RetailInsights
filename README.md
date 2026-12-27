# RetailInsights

RetailInsights is a full-stack retail operations and analytics dashboard. It combines a responsive React interface, a Flask REST API, and a relational SQLite database to help a small retailer understand performance, maintain a product catalog, manage customers, and report on orders.

## Features

- Revenue, gross profit, order, average order value, and customer KPIs
- Date-filterable sales and profit trends, category mix, top products, and recent orders
- Product and customer search, create, update, and delete
- Sale recording with customer association, line items, and stock validation/deduction
- Sale status tracking; cancellation restores inventory once
- Date-range sales report with CSV export
- Reproducible demo data seeded automatically in a new database
- JSON API errors and server-side field, date, quantity, email, and stock validation

## Stack

- Frontend: React 18, Vite 6, Recharts, Lucide
- Backend: Python 3.10+, Flask, python-dotenv
- Database: SQLite (Python standard library)

## Run locally

Install Python 3.10+ and Node.js 18+ (npm is included). Open two terminals from the project root.

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.main
```

The API starts at `http://127.0.0.1:5000`. On first run it creates `database/retail_insights.db`, applies `database/schema.sql`, and inserts reproducible sample products, customers, and orders.

### 2. Frontend

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open the Vite URL shown in the terminal (normally `http://localhost:5173`). Vite proxies `/api` requests to the Flask server.

For the deployed frontend, set `VITE_API_BASE_URL` to the backend API URL, including `/api` (for example, `https://retailinsights-backend.onrender.com/api`), in the frontend hosting provider's build environment and redeploy. In PowerShell, run the production build with `npm.cmd --prefix frontend run build` from the project root.

### Configuration

Copy `.env.example` to `.env` at the project root and adjust values if needed. `RETAILINSIGHTS_DATABASE` can be an absolute path or a path relative to the project root. Defaults work without a `.env` file.

### Tests and demo data

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest
```

From the project root, generate CSV demo data in `datasets/generated/`:

```powershell
backend\.venv\Scripts\python.exe datasets\generate_dataset.py
```

The CSV generator is reproducible (seed `42` by default); generated files can be safely removed and recreated.

## REST API

All endpoints are prefixed with `/api`. See [API documentation](documentation/api_documentation.md) for request and response examples.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | API health check |
| GET | `/dashboard?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` | KPI and chart aggregates |
| GET, POST | `/products` | Search/list or create products |
| PUT, DELETE | `/products/<id>` | Update or delete a product |
| GET, POST | `/customers` | Search/list or create customers |
| PUT, DELETE | `/customers/<id>` | Update or delete a customer |
| GET, POST | `/sales` | Filter sales or record an order |
| PATCH | `/sales/<id>` | Update order status |
| GET | `/reports/sales?start_date=…&end_date=…` | Date-wise sales report |

## Project layout

```text
backend/app/        Flask app, routes, validation, database and analytics services
backend/tests/      API and inventory behavior tests
database/           SQLite schema and reusable analytics SQL
datasets/           Reproducible CSV demo-data generator
documentation/      Architecture, schema, API and project guides
frontend/src/       React dashboard, pages, reusable components and utilities
```
