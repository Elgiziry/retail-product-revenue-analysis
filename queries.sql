-- Product revenue analysis, 2023 vs 2024 (SQLite)
-- Tables: sales(OrderID, OrderDate, ProductKey, Amount), products(ProductKey, ProductName, Category)
-- analysis.py runs these queries and compares them with pandas.

-- name: orphan_sales
-- Sales rows whose product is missing from the products table (expected: 0)
SELECT COUNT(*) AS orphan_rows
FROM sales AS s
LEFT JOIN products AS p ON p.ProductKey = s.ProductKey
WHERE p.ProductKey IS NULL;

-- name: category_year
-- Revenue per category and year, compared with the previous year
WITH yearly AS (
    SELECT p.Category,
           CAST(SUBSTR(s.OrderDate, 1, 4) AS INTEGER) AS year,
           COUNT(*)      AS orders,
           SUM(s.Amount) AS revenue
    FROM sales AS s
    JOIN products AS p ON p.ProductKey = s.ProductKey
    GROUP BY p.Category, year
)
SELECT Category,
       year,
       orders,
       revenue,
       revenue - LAG(revenue) OVER (PARTITION BY Category ORDER BY year) AS change_egp,
       ROUND(100.0 * revenue / SUM(revenue) OVER (PARTITION BY year), 1)  AS share_pct
FROM yearly
ORDER BY year, revenue DESC;

-- name: product_rank_2024
-- Products ranked by 2024 revenue
SELECT p.ProductName,
       SUM(s.Amount) AS revenue,
       RANK() OVER (ORDER BY SUM(s.Amount) DESC) AS revenue_rank
FROM sales AS s
JOIN products AS p ON p.ProductKey = s.ProductKey
WHERE s.OrderDate BETWEEN '2024-01-01' AND '2024-12-31'
GROUP BY p.ProductName
ORDER BY revenue_rank;
