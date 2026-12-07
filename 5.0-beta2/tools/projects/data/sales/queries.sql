SELECT region,
       COUNT(*)        AS orders,
       SUM(total)      AS revenue
FROM orders
WHERE placed_at >= '2026-01-01'
GROUP BY region
ORDER BY revenue DESC
LIMIT 5;
