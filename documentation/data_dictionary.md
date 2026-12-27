# Data Dictionary

The live database definition is in `database/schema.sql`. Monetary values are USD and stored as SQLite numeric values. Dates use ISO `YYYY-MM-DD`.

## products

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | integer | Internal product identifier |
| `sku` | text | Required unique stock-keeping unit |
| `name` | text | Product display name |
| `category` | text | Product category |
| `description` | text | Optional product description |
| `price` | real | Current unit selling price; nonnegative |
| `cost` | real | Current unit cost; nonnegative and no greater than price through the API |
| `stock` | integer | Available units; nonnegative |
| `reorder_level` | integer | Low-stock threshold |
| `created_at`, `updated_at` | text | SQLite timestamps |

## customers

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | integer | Internal customer identifier |
| `first_name`, `last_name` | text | Required customer name |
| `email` | text | Required, validated, case-insensitive unique email |
| `phone` | text | Optional telephone number |
| `city`, `state` | text | Optional location |
| `joined_at` | text | Registration date |

Collection API results add `orders` (non-cancelled order count) and `spend` (lifetime revenue).

## sales

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | integer | Internal order identifier |
| `customer_id` | integer/null | Optional customer reference |
| `order_date` | text | ISO date used for date-range reports |
| `status` | text | `completed`, `pending`, or `cancelled` |
| `inventory_deducted` | integer | Whether stock has been deducted for this order |
| `created_at` | text | Creation timestamp |

Sale list results include `customer_name`, `customer_email`, `total`, `profit`, `units`, and `items`.

## sale_items

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | integer | Internal order-line identifier |
| `sale_id` | integer | Parent sale |
| `product_id` | integer/null | Current catalog reference, nullable after product deletion |
| `product_name` | text | Name snapshot at time of sale |
| `quantity` | integer | Positive units purchased |
| `unit_price` | real | Selling price snapshot |
| `unit_cost` | real | Cost snapshot used for gross profit |

## Dashboard response

`summary` contains `revenue`, `profit`, `orders`, total `customers`, `new_customers`, `average_order_value`, and percentage `changes` vs. the immediately preceding period of the same length. `sales_trend` is a date-complete series of revenue, profit, and order count. `categories`, `top_products`, and `recent_sales` contain chart and table records.
