"""Day 37 — Mini Project 3 (din 1/3): CSV -> Clean JSON ETL ka core

ETL = Extract, Transform, Load:
  Extract   : CSV padho
  Transform : har row validate karo, kharab rows alag karo, clean data banao
  Load      : clean JSON file likho

Yahi cloud data pipelines ka sabse common kaam hai (S3 mein CSV aaya ->
Lambda ne clean kiya -> clean JSON/Parquet aage gaya).
Ye file aage cloud-data-automation repo ke etl.py mein jaayegi.

Chalao: python Day37_challenge.py
"""

import csv
import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
INPUT_CSV = BASE / "day37_sales.csv"
OUTPUT_JSON = BASE / "day37_clean.json"

REQUIRED_COLUMNS = ["order_id", "date", "product", "quantity", "unit_price"]


# ---------------- 1) Data model ----------------
@dataclass
class CleanOrder:
    order_id: str
    date: str
    product: str
    quantity: int
    unit_price: float
    total: float


@dataclass
class RowError:
    line: int
    reason: str
    raw: dict


# ---------------- 2) EXTRACT ----------------
def read_csv(path: Path) -> tuple[list[dict], list[str]]:
    """CSV padho aur header check karo."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        header = reader.fieldnames or []

    missing = [c for c in REQUIRED_COLUMNS if c not in header]
    if missing:
        raise ValueError(f"CSV mein ye columns nahi hain: {missing}")
    return rows, header


# ---------------- 3) TRANSFORM ----------------
def validate_row(row: dict, line: int) -> tuple[CleanOrder | None, RowError | None]:
    """Ek row check karo. Theek ho to CleanOrder, warna RowError."""
    missing = [c for c in REQUIRED_COLUMNS if not (row.get(c) or "").strip()]
    if missing:
        return None, RowError(line, f"khali columns: {missing}", row)

    try:
        quantity = int(row["quantity"])
        unit_price = float(row["unit_price"])
    except (TypeError, ValueError):
        return None, RowError(line, "quantity/unit_price number nahi hai", row)

    if quantity <= 0:
        return None, RowError(line, "quantity 0 se bada hona chahiye", row)
    if unit_price < 0:
        return None, RowError(line, "unit_price negative hai", row)

    try:
        order_date = datetime.strptime(row["date"].strip(), "%Y-%m-%d").date().isoformat()
    except ValueError:
        return None, RowError(line, f"date galat format: {row['date']}", row)

    return CleanOrder(
        order_id=row["order_id"].strip(),
        date=order_date,
        product=row["product"].strip().title(),
        quantity=quantity,
        unit_price=round(unit_price, 2),
        total=round(quantity * unit_price, 2),
    ), None


def transform(rows: list[dict]) -> tuple[list[CleanOrder], list[RowError]]:
    """Saari rows validate karo + duplicate order_id hatao."""
    clean: list[CleanOrder] = []
    errors: list[RowError] = []
    seen_ids: set[str] = set()

    for line, row in enumerate(rows, start=2):        # line 1 = header
        order, error = validate_row(row, line)
        if error:
            errors.append(error)
            continue
        if order.order_id in seen_ids:
            errors.append(RowError(line, f"duplicate order_id: {order.order_id}", row))
            continue
        seen_ids.add(order.order_id)
        clean.append(order)

    return clean, errors


def summarize(orders: list[CleanOrder]) -> dict:
    if not orders:
        return {"orders": 0, "revenue": 0.0, "top_product": None, "by_product": {}}

    revenue = round(sum(o.total for o in orders), 2)
    by_product: dict[str, float] = {}
    for o in orders:
        by_product[o.product] = round(by_product.get(o.product, 0) + o.total, 2)

    top = max(by_product.items(), key=lambda kv: kv[1])
    return {
        "orders": len(orders),
        "units": sum(o.quantity for o in orders),
        "revenue": revenue,
        "average_order_value": round(revenue / len(orders), 2),
        "top_product": {"name": top[0], "revenue": top[1]},
        "by_product": dict(sorted(by_product.items(), key=lambda kv: -kv[1])),
    }


# ---------------- 4) LOAD ----------------
def build_report(orders: list[CleanOrder], errors: list[RowError], source: str, input_rows: int) -> dict:
    return {
        "source": source,
        "processed_at": datetime.now().isoformat(timespec="seconds"),
        "input_rows": input_rows,
        "clean_rows": len(orders),
        "rejected_rows": len(errors),
        "errors": [{"line": e.line, "reason": e.reason} for e in errors],
        "summary": summarize(orders),
        "records": [asdict(o) for o in orders],
    }


def run(input_path: Path, output_path: Path) -> dict:
    rows, _ = read_csv(input_path)
    orders, errors = transform(rows)
    report = build_report(orders, errors, input_path.name, len(rows))

    output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


# ---------------- 5) Demo ----------------
if __name__ == "__main__":
    # Sample CSV — jaan-boojh ke 5 kharab rows
    SAMPLE = """order_id,date,product,quantity,unit_price
A1001,2026-12-01,notebook,2,99.50
A1002,2026-12-01,pen,10,10.00
A1003,2026-12-02,bag,1,1499.00
A1004,2026-12-02,notebook,3,99.50
A1005,2026-12-03,bottle,2,349.00
A1006,21-12-2026,pen,5,10.00
A1007,2026-12-04,bag,0,1499.00
A1008,2026-12-04,notebook,1,99.50
A1001,2026-12-05,pen,2,10.00
A1009,2026-12-05,lamp,1,789.00
A1010,2026-12-05,,2,100.00
A1011,2026-12-06,mouse,abc,499.00
"""
    INPUT_CSV.write_text(SAMPLE, encoding="utf-8")

    print("=== ETL chalu ===")
    report = run(INPUT_CSV, OUTPUT_JSON)

    print(f"input rows   : {report['input_rows']}")
    print(f"clean rows   : {report['clean_rows']}")
    print(f"rejected     : {report['rejected_rows']}")

    print("\n--- Rejected rows ---")
    for err in report["errors"]:
        print(f"  line {err['line']:>2}: {err['reason']}")

    s = report["summary"]
    print("\n--- Summary ---")
    print(f"  revenue        : Rs {s['revenue']:,.2f}")
    print(f"  units          : {s['units']}")
    print(f"  avg order value: Rs {s['average_order_value']:,.2f}")
    print(f"  top product    : {s['top_product']['name']} (Rs {s['top_product']['revenue']:,.2f})")

    print("\n  product wise:")
    for product, amount in s["by_product"].items():
        print(f"    {product:<10} Rs {amount:>9,.2f}")

    print("\n--- Clean JSON (pehla record) ---")
    print(json.dumps(report["records"][0], indent=2))

    print(f"\noutput file: {OUTPUT_JSON.name} ({OUTPUT_JSON.stat().st_size} bytes)")

    # cleanup (repo saaf rahe)
    INPUT_CSV.unlink(missing_ok=True)
    OUTPUT_JSON.unlink(missing_ok=True)
    print("cleanup ho gaya:", sorted(p.name for p in BASE.glob("day37*")) or "koi file nahi")

    print("""================ YAAD RAKHO ================
1. ETL = Extract (padho) -> Transform (validate/clean) -> Load (likho)
2. Header check karo pehle — column missing ho to saaf error do
3. Har row ke 2 nateeje: clean record YA error (line number ke saath)
4. Kharab row par rukna nahi — usko alag list mein daalo, baaki process karo
5. Duplicate detection: set mein id rakho (fast check)
6. Line number 2 se shuru hota hai (line 1 header hai)
7. Output mein summary + errors dono rakho — audit ke liye zaroori
8. Kal isi ka CLI (--input --out --dry-run) + exit codes, parso tests
============================================
""")
