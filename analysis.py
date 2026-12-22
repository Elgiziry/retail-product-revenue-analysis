"""Compare 2023 and 2024 revenue by category with pandas, then check it with SQL.

Run: python analysis.py
"""
import re
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent

# Load and inspect
sales = pd.read_csv(HERE / "data" / "Sales.csv", parse_dates=["OrderDate"])
products = pd.read_csv(HERE / "data" / "Products.csv")
print("Sales rows:", len(sales), "| Products:", len(products))
print("Missing values:", int(sales.isna().sum().sum()), "| Repeated OrderID:", sales["OrderID"].duplicated().sum())

# Join: every sale must keep exactly one product
df = sales.merge(products, on="ProductKey", how="left", validate="many_to_one")
assert len(df) == len(sales) and df["Category"].notna().all(), "Join lost or duplicated rows"
df["year"] = df["OrderDate"].dt.year

# Results
total = df.groupby("year")["Amount"].sum()
by_cat = df.pivot_table(index="Category", columns="year", values="Amount", aggfunc=["sum", "count", "mean"])
revenue = by_cat["sum"].copy()
revenue["change_EGP"] = revenue[2024] - revenue[2023]
revenue["change_%"] = (revenue["change_EGP"] / revenue[2023] * 100).round(1)
revenue["share_2024_%"] = (revenue[2024] / total[2024] * 100).round(1)
print(f"\nTotal 2023: {total[2023]:,} | Total 2024: {total[2024]:,} | "
      f"Change: {total[2024] - total[2023]:+,} ({total[2024] / total[2023] - 1:+.2%})")
print("\nRevenue by category (EGP):\n", revenue)
print("\nOrders by category:\n", by_cat["count"])
print("\nAverage order value by category:\n", by_cat["mean"].round(2))

# Independent check in SQL, starting from the raw files
con = sqlite3.connect(":memory:")
pd.read_csv(HERE / "data" / "Sales.csv").to_sql("sales", con, index=False)
products.to_sql("products", con, index=False)
parts = re.split(r"-- name: (\w+)\n", (HERE / "queries.sql").read_text(encoding="utf-8"))[1:]
queries = dict(zip(parts[::2], parts[1::2]))
result = {name: pd.read_sql(sql, con) for name, sql in queries.items()}
con.close()
for name, table in result.items():
    print(f"\nSQL {name}:\n", table)

sql_cat = result["category_year"].pivot(index="Category", columns="year", values="revenue")
assert result["orphan_sales"].iloc[0, 0] == 0, "A sale has no matching product"
assert (sql_cat == by_cat["sum"]).all().all(), "pandas and SQL category totals differ"
print("\nChecks passed: pandas and SQL match for every category and year.")

# Chart
plot = revenue.sort_values("change_EGP")
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.barh(plot.index, plot["change_EGP"], color=["#c0504d" if v < 0 else "#1f5fa8" for v in plot["change_EGP"]])
for i, (value, pct) in enumerate(zip(plot["change_EGP"], plot["change_%"])):
    ax.text(value + (120 if value > 0 else -120), i, f"{value:+,} ({pct:+.1f}%)",
            va="center", ha="left" if value > 0 else "right", fontsize=9)
ax.axvline(0, color="#444", linewidth=0.8)
ax.set_xlim(-7800, 7000)
ax.set_xlabel("Revenue change 2023 to 2024 (EGP)")
ax.set_title("Accessories growth was cancelled out by the Furniture decline", loc="left", fontweight="bold")
ax.spines[["top", "right", "left"]].set_visible(False)
fig.tight_layout()
(HERE / "images").mkdir(exist_ok=True)
fig.savefig(HERE / "images" / "category_change.png", dpi=150)
