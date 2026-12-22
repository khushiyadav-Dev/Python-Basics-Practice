"""Day 38 — Mini Project 3 (din 2/3): ETL ka CLI

Kal ka core + aaj ka CLI:
    python Day38_challenge.py --input sales.csv --out clean.json
    python Day38_challenge.py --input sales.csv --dry-run
    python Day38_challenge.py --input sales.csv --strict      # ek bhi kharab row ho to fail

Exit codes: 0 = success, 1 = fail (CI isi par chalti hai)

Chalao: python Day38_challenge.py
"""

import argparse
import csv
import json
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
REQUIRED_COLUMNS = ["order_id", "date", "product", "quantity", "unit_price"]


# ======================= CORE (din 1) =======================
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


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        header = reader.fieldnames or []
    missing = [c for c in REQUIRED_COLUMNS if c not in header]
    if missing:
        raise ValueError(f"CSV mein ye columns nahi hain: {missing}")
    return rows


def validate_row(row: dict, line: int) -> tuple[CleanOrder | None, RowError | None]:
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
    clean, errors, seen = [], [], set()
    for line, row in enumerate(rows, start=2):
        order, error = validate_row(row, line)
        if error:
            errors.append(error)
            continue
        if order.order_id in seen:
            errors.append(RowError(line, f"duplicate order_id: {order.order_id}", row))
            continue
        seen.add(order.order_id)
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


def build_report(orders, errors, source: str, input_rows: int) -> dict:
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


# ======================= CLI (aaj ka kaam) =======================
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="etl",
        description="CSV ko validate karke clean JSON banao",
    )
    parser.add_argument("--input", required=True, help="input CSV file")
    parser.add_argument("--out", default="clean.json", help="output JSON file (default clean.json)")
    parser.add_argument("--dry-run", action="store_true", help="kuch na likho, sirf report dikhao")
    parser.add_argument("--strict", action="store_true", help="ek bhi kharab row ho to exit 1")
    parser.add_argument("--quiet", action="store_true", help="sirf final line print karo")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    input_path = Path(args.input)
    out_path = Path(args.out)

    # ---- input checks ----
    if not input_path.exists():
        print(f"Error: input file nahi mili -> {input_path}", file=sys.stderr)
        return 1
    if input_path.suffix.lower() != ".csv":
        print(f"Error: input .csv hona chahiye -> {input_path.name}", file=sys.stderr)
        return 1

    # ---- extract + transform ----
    try:
        rows = read_csv(input_path)
    except (ValueError, OSError, UnicodeDecodeError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1

    orders, errors = transform(rows)

    if not orders:
        print("Error: ek bhi valid row nahi mili", file=sys.stderr)
        return 1

    report = build_report(orders, errors, input_path.name, len(rows))

    # strict mode: kharab row ho to file likhne se PEHLE fail karo
    # (warna aadha-adhoora output file ban jaayegi)
    if args.strict and errors:
        print(f"FAIL: strict mode — {len(errors)} kharab rows, output nahi likhi", file=sys.stderr)
        for err in errors:
            print(f"  line {err.line}: {err.reason}", file=sys.stderr)
        return 1

    # ---- load ----
    if args.dry_run:
        if not args.quiet:
            print(f"[dry-run] {out_path.name} nahi likhi jayegi")
    else:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # ---- report ----
    if not args.quiet:
        print(f"input rows : {report['input_rows']}")
        print(f"clean rows : {report['clean_rows']}")
        print(f"rejected   : {report['rejected_rows']}")
        if report["errors"]:
            print("\nrejected rows:")
            for err in report["errors"]:
                print(f"  line {err['line']:>2}: {err['reason']}")
        s = report["summary"]
        print(f"\nrevenue    : Rs {s['revenue']:,.2f}")
        print(f"top product: {s['top_product']['name']}")

    print(f"summary: {report['clean_rows']} clean, {report['rejected_rows']} rejected"
          + (" (dry-run)" if args.dry_run else f" -> {out_path.name}"))

    return 0


# ======================= DEMO =======================
if __name__ == "__main__":
    SAMPLE = """order_id,date,product,quantity,unit_price
A1001,2026-12-01,notebook,2,99.50
A1002,2026-12-01,pen,10,10.00
A1003,2026-12-02,bag,1,1499.00
A1004,2026-12-03,bottle,2,349.00
A1006,21-12-2026,pen,5,10.00
A1007,2026-12-04,bag,0,1499.00
"""
    demo_in = BASE / "day38_sales.csv"
    demo_out = BASE / "day38_clean.json"
    demo_in.write_text(SAMPLE, encoding="utf-8")

    print("1) $ python Day38_challenge.py --input day38_sales.csv --out day38_clean.json")
    main(["--input", str(demo_in), "--out", str(demo_out)])

    print("\n2) dry-run (file nahi banegi):")
    demo_out.unlink(missing_ok=True)
    main(["--input", str(demo_in), "--out", str(demo_out), "--dry-run"])
    print("   file bani?", demo_out.exists())

    print("\n3) strict mode (kharab rows hain to fail, file bhi nahi banti):")
    code = main(["--input", str(demo_in), "--out", str(demo_out), "--strict", "--quiet"])
    print("   exit code:", code)

    print("\n4) galat input file:")
    code = main(["--input", str(BASE / "na_hai.csv")])
    print("   exit code:", code)

    print("\n5) galat extension:")
    txt = BASE / "day38_notes.txt"
    txt.write_text("hello", encoding="utf-8")
    code = main(["--input", str(txt)])
    print("   exit code:", code)

    print("\n6) help (terminal mein: --help)")
    build_parser().print_help()

    for p in (demo_in, demo_out, txt):
        p.unlink(missing_ok=True)
    print("cleanup ho gaya:", sorted(p.name for p in BASE.glob("day38*")) or "koi file nahi")

    print("""================ YAAD RAKHO ================
1. CLI = argparse + main() jo exit code return kare (0 ok, 1 fail)
2. --dry-run: sab check karo par file na likho (galti se data overwrite se bachav)
3. --strict: ek bhi kharab row par fail — production pipelines mein common
4. --quiet: sirf ek line output — cron/CI logs ke liye
5. Error messages stderr par, normal output stdout par
6. File extension/format pehle check karo — baad mein error dhoondhna mushkil hota hai
7. Kal isi project ke tests + README (din 3/3)
============================================
""")
