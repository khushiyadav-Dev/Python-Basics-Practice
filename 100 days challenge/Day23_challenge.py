"""Day 23 — pandas basics (data ko table ki tarah handle karna)

pandas ek library hai jo CSV/JSON data ko Excel jaisi table (DataFrame) mein
laa deti hai — filter, group, summary sab ek line mein.

Pehle install karna padega (ek hi baar):
    pip install pandas

Chalao: python Day23_challenge.py
"""

import sys
from pathlib import Path

BASE = Path(__file__).parent
csv_path = BASE / "day23_sales.csv"

try:
    import pandas as pd
except ImportError:
    print("pandas install nahi hai. Terminal mein chalao:  pip install pandas")
    print("Phir ye file dobara chalao.")
    sys.exit(1)

print("pandas version:", pd.__version__)

# ---------------- 1) DataFrame banana (list of dicts se) ----------------
data = [
    {"order_id": 1, "product": "Notebook", "city": "Delhi", "qty": 2, "price": 99.5, "rating": 4.5},
    {"order_id": 2, "product": "Pen", "city": "Mumbai", "qty": 10, "price": 10.0, "rating": 4.0},
    {"order_id": 3, "product": "Bag", "city": "Pune", "qty": 1, "price": 1499.0, "rating": 5.0},
    {"order_id": 4, "product": "Notebook", "city": "Delhi", "qty": 3, "price": 99.5, "rating": 3.5},
    {"order_id": 5, "product": "Bottle", "city": "Jaipur", "qty": 2, "price": 349.0, "rating": 4.2},
    {"order_id": 6, "product": "Pen", "city": "Delhi", "qty": 5, "price": 10.0, "rating": 4.8},
]

df = pd.DataFrame(data)

print("\n1) DataFrame:")
print(df)

# ---------------- 2) Basic info ----------------
print("\n2) Basic info:")
print("shape    :", df.shape, "(rows, columns)")
print("columns  :", list(df.columns))
print("dtypes   :")
print(df.dtypes)

print("\nhead(3):")
print(df.head(3))
print("\ndescribe():")
print(df.describe().round(2))

# ---------------- 3) Column select aur naya column ----------------
print("\n3) Columns:")
print("sirf product column:", df["product"].tolist())

df["total"] = df["qty"] * df["price"]        # vectorized — loop ki zaroorat nahi
print("\ntotal column add karne ke baad:")
print(df[["order_id", "product", "qty", "price", "total"]])

# ---------------- 4) Filter (condition se rows) ----------------
print("\n4) Filter:")
print("total > 500 wale:")
print(df[df["total"] > 500][["order_id", "product", "total"]])

print("\nDelhi ke orders:")
print(df[df["city"] == "Delhi"][["order_id", "product", "city"]])

# do conditions (brackets zaroori hain)
print("\nDelhi AND total > 100:")
print(df[(df["city"] == "Delhi") & (df["total"] > 100)][["order_id", "product", "total"]])

print("\nMumbai YA Pune:")
print(df[df["city"].isin(["Mumbai", "Pune"])][["order_id", "city"]])

# ---------------- 5) Sort ----------------
print("\n5) Sort (total desc):")
print(df.sort_values("total", ascending=False)[["order_id", "product", "total"]].head(3))

# ---------------- 6) Group by (sabse kaam ka) ----------------
print("\n6) City wise summary:")
print(df.groupby("city")["total"].agg(["sum", "mean", "count"]).round(2))

print("\nProduct wise total (sabse zyada pehle):")
print(df.groupby("product")["total"].sum().sort_values(ascending=False))

# ---------------- 7) value_counts ----------------
print("\n7) Kitne orders kis city se:", df["city"].value_counts().to_dict())

# ---------------- 8) Missing values ----------------
df2 = df.copy()
df2.loc[2, "rating"] = None          # ek value hata di

print("\n8) Missing values:")
print("kahan missing hai:", df2["rating"].isna().sum(), "row")
print("fillna ke baad:", df2["rating"].fillna(df2["rating"].mean()).round(2).tolist())

# ---------------- 9) CSV save + wapas padhna ----------------
df.to_csv(csv_path, index=False)
print("\n9) CSV save:", csv_path.name, "| size:", csv_path.stat().st_size, "bytes")

back = pd.read_csv(csv_path)
print("wapas padha shape:", back.shape)
print("total revenue (CSV se):", round(back["total"].sum(), 2))

# ---------------- 10) Loop vs pandas (farak samjho) ----------------
print("\n10) Same kaam, do tarike:")
loop_total = 0
for row in data:
    loop_total += row["qty"] * row["price"]
print("    loop se  :", round(loop_total, 2))
print("    pandas se:", round(df["total"].sum(), 2))

# ---------------- 11) Cleanup ----------------
csv_path.unlink(missing_ok=True)
print("\n11) Cleanup ho gaya:", sorted(p.name for p in BASE.glob("day23*")) or "koi file nahi")

print("""================ YAAD RAKHO ================
1. pd.DataFrame(list_of_dicts) se table banti hai
2. df.shape, df.columns, df.dtypes, df.describe() — pehle yahi dekho
3. Column: df["col"] | do column: df[["a", "b"]]
4. Filter: df[df["x"] > 10] | do condition: (df["a"] > 1) & (df["b"] == "x")
5. Naya column: df["total"] = df["qty"] * df["price"] (loop nahi chahiye)
6. groupby("col")["num"].agg(["sum","mean","count"]) — report ka core
7. sort_values("col", ascending=False) | value_counts() se ginti
8. isna().sum() se missing count, fillna() se bharo
9. df.to_csv(index=False) aur pd.read_csv() se save/load
============================================
""")
  
