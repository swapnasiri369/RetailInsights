-- Revenue and gross profit by day
SELECT s.order_date,
       ROUND(SUM(si.quantity * si.unit_price), 2) AS revenue,
       ROUND(SUM(si.quantity * (si.unit_price - si.unit_cost)), 2) AS gross_profit,
       COUNT(DISTINCT s.id) AS orders
FROM sales AS s
JOIN sale_items AS si ON si.sale_id = s.id
WHERE s.status != 'cancelled'
  AND s.order_date BETWEEN :start_date AND :end_date
GROUP BY s.order_date
ORDER BY s.order_date;

-- Best-selling products in the selected period
SELECT si.product_name,
       SUM(si.quantity) AS units_sold,
       ROUND(SUM(si.quantity * si.unit_price), 2) AS revenue
FROM sale_items AS si
JOIN sales AS s ON s.id = si.sale_id
WHERE s.status != 'cancelled'
  AND s.order_date BETWEEN :start_date AND :end_date
GROUP BY si.product_name
ORDER BY revenue DESC
LIMIT 10;

-- Customer lifetime value and order counts
SELECT c.id,
       c.first_name || ' ' || c.last_name AS customer_name,
       COUNT(DISTINCT CASE WHEN s.status != 'cancelled' THEN s.id END) AS orders,
       ROUND(COALESCE(SUM(CASE WHEN s.status != 'cancelled'
         THEN si.quantity * si.unit_price ELSE 0 END), 0), 2) AS lifetime_value
FROM customers AS c
LEFT JOIN sales AS s ON s.customer_id = c.id
LEFT JOIN sale_items AS si ON si.sale_id = s.id
GROUP BY c.id
ORDER BY lifetime_value DESC;
