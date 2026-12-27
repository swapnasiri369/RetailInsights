# Interview Questions

### 1. Why use SQLite for this project?

SQLite makes the portfolio app easy to run locally without database-server setup. The schema, SQL, foreign keys, transactions, and indexes still demonstrate relational database design. A production multi-user deployment could move to PostgreSQL with a migration layer.

### 2. How is revenue calculated?

Revenue is the sum of quantity times the unit-price snapshot on each sale line. It is not copied onto the sale row, which avoids totals drifting away from line items.

### 3. How do you calculate profit?

Gross profit is the sum of quantity times the difference between line unit price and unit cost. Capturing both values at the time of sale preserves historical margins when a product's current price or cost changes.

### 4. How does the API prevent overselling?

Sale creation obtains an immediate SQLite write transaction before reading stock. It validates all quantities together, writes the sale and lines, and updates stock before committing. Any exception rolls back all writes.

### 5. What happens when a sale is cancelled?

The cancellation transaction checks the `inventory_deducted` flag, returns line quantities once, and clears the flag. Cancelled orders are excluded from revenue/profit/order metrics and cannot be reopened.

### 6. Why keep product names and prices on sale items?

These are snapshots. Historical reports remain accurate when catalog details change or a product is deleted. The nullable product foreign key preserves the line while allowing catalog cleanup.

### 7. How is input validated?

The backend validates values independently of browser controls: JSON shape, required/optional fields, lengths, email format, finite nonnegative numbers, date order, SKU/email uniqueness, customer/product references, and stock. SQL placeholders prevent user input from becoming SQL syntax.

### 8. How are dashboard KPIs compared?

For the selected inclusive date interval, the API calculates a preceding interval with the same number of calendar days. It returns percentage changes for revenue, gross profit, and orders.

### 9. What would you change before production?

Add authentication and role-based authorization, a managed database with migrations/backups, audit logging, server-side pagination, integration monitoring, stricter deployment CORS/security headers, and data-retention/privacy controls.

### 10. How can the app be tested?

Run `pytest` from `backend/`. Tests use a temporary SQLite database and cover analytics, CRUD, input errors, unique customer email, transactional stock checks, and idempotent cancellation.
