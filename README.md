# Retail product revenue analysis: 2023 vs 2024

*Reference example for a course assignment, prepared with the help of an AI assistant. The AI-use text shows how a student would fill in that part.*

## Business Question

Total revenue barely moved between 2023 and 2024. Which product categories grew, which declined, and did the change come from the number of orders or from their value?

## Data

- `data/Sales.csv`: 120 sales from January 2023 to December 2024, with order ID, date, product key and amount in EGP.
- `data/Products.csv`: 6 products in 3 categories.
- **Safe data:** both files are synthetic practice data. They contain no customers, contact details or real company records.

## Approach

1. Inspected both files: no missing values and no repeated order IDs.
2. Joined sales to products on `ProductKey` and confirmed that all 120 sales kept exactly one product.
3. Compared revenue, order count and average order value by category and year in pandas.
4. Repeated the totals in SQL with joins, `GROUP BY` and window functions (`LAG`, `RANK`), and in Excel with SUMIFS and a PivotTable.

## Results

![Revenue change by category](images/category_change.png)

| Result | Comparison | Source |
|---|---|---|
| Total revenue was flat: 94,920 EGP in 2024 | 94,980 EGP in 2023, a change of -60 EGP (-0.06%) | `analysis.py`, `revenue_check.xlsx` |
| Accessories grew 22.8% to 22,320 EGP | 18,180 EGP in 2023 | `queries.sql`, query `category_year` |
| Furniture fell 10.5% to 46,200 EGP | 51,600 EGP in 2023; still the largest category at 48.7% of 2024 revenue | `queries.sql`, query `category_year` |
| The change came from order value, not order count | 60 orders in each year, and the same count per category; the average Furniture order fell from 4,300 to 3,850 EGP | `analysis.py`, order count and average tables |

**Main message:** a flat total hid two opposite movements. Growth in Accessories and Electronics was cancelled out by Furniture.

## Validation Evidence

| Check | pandas | SQL | Excel | Difference |
|---|---|---|---|---|
| Total 2023 (EGP) | 94,980 | 94,980 | 94,980 | 0 |
| Total 2024 (EGP) | 94,920 | 94,920 | 94,920 | 0 |
| Furniture 2024 (EGP) | 46,200 | 46,200 | 46,200 | 0 |
| Accessories 2024 (EGP) | 22,320 | 22,320 | 22,320 | 0 |

- `analysis.py` stops with an error if any pandas and SQL category total differs.
- The `orphan_sales` query returns 0, so every sale has a matching product.
- All 8 totals in `revenue_check.xlsx` show a difference of 0.

## AI Use and Verification

An AI assistant suggested clearer wording for this README. It received my own text with every figure replaced by `[X]`, and no data rows. I compared each sentence with the script output and removed one sentence that explained the Furniture decline, because the data does not show a cause.

## Limitations and Next Steps

- The data is synthetic and small (120 rows), so the results describe this file, not a real market.
- There is no cost, discount or quantity column. The analysis cannot explain why order values changed.
- Next step: rebuild the report in Power BI with a marked Date table and DAX growth measures.

## Files and How to Reproduce

| File | Purpose |
|---|---|
| `analysis.py` | Full analysis, SQL comparison and chart |
| `queries.sql` | The 3 SQL queries |
| `revenue_check.xlsx` | Excel totals and PivotTable |
| `data/` | The 2 source files |
| `images/` | The chart shown above |

```
pip install pandas matplotlib
python analysis.py
```

The last printed line should be `Checks passed: pandas and SQL match for every category and year.`
