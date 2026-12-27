# Python Explanation

The API is a Flask application backed by Python's built-in `sqlite3` module. This keeps the example lightweight while still demonstrating a clean separation between HTTP handling, validation, and retail business logic.

## Request lifecycle

1. `create_app()` registers API routes, JSON error handling, CORS headers, and an application context teardown callback.
2. The first database access in a request creates a connection stored in Flask's `g`; the connection uses `sqlite3.Row` and enables foreign keys.
3. Route handlers parse query/body data and use shared helpers in `schemas/validation.py`.
4. `services/retail_service.py` performs parameterized SQL and returns dictionaries/aggregates.
5. Flask serializes the response; the teardown callback closes the request-scoped connection.

## Transactions and inventory

Creating an order begins an SQLite `BEGIN IMMEDIATE` transaction. It checks every requested product and total requested quantity, validates the customer, saves the sale and line snapshots, and decrements inventory. Any failure rolls back the whole transaction.

Changing status also uses a transaction. Stock is returned only if `inventory_deducted` is true, and the flag is cleared on cancellation so a repeated cancel cannot return stock twice. Cancelled orders cannot be reopened.

## Validation and errors

The backend validates date format and order, finite nonnegative monetary values, integer quantities, text lengths, email syntax, SKU/email uniqueness, and stock availability. API errors are JSON with meaningful 4xx codes. Unexpected server errors are logged and returned as a generic JSON 500 response.

## Seed data and tests

`services/sample_data.py` deterministically seeds 12 sample products, 20 fictional customers, and 180 dated sales when the database is new. `backend/tests/test_api.py` tests API behavior, validation, analytics, and inventory rollback/restore rules with a temporary database.
