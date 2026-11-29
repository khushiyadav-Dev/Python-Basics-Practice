"""Day 15 — Mini Project 1 (din 3/3): tests + final polish

Is file mein do hisse hain:
  1) Upar app ka code (day 13 + day 14 ka final version)
  2) Neeche tests — jo check karte hain ki app sahi kaam kar raha hai

Chalao: python Day15_challenge.py
"""

import json
import unittest
from dataclasses import dataclass, asdict
from datetime import date
from pathlib import Path

DATA_FILE = Path(__file__).parent / "expenses.json"

CATEGORIES = {"food", "travel", "shopping", "bills", "education", "other"}
MAX_NOTE_LEN = 60


# ======================= 1) APP CODE =======================
@dataclass
class Expense:
    id: int
    amount: float
    category: str
    note: str = ""
    date: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Expense":
        return cls(
            id=int(d["id"]),
            amount=float(d["amount"]),
            category=str(d["category"]),
            note=d.get("note", ""),
            date=d.get("date", ""),
        )


def load_expenses(path: Path = DATA_FILE) -> list[Expense]:
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print(f"Warning: {path.name} kharab hai, khali list se shuru")
        return []
    return [Expense.from_dict(item) for item in raw]


def save_expenses(expenses: list[Expense], path: Path = DATA_FILE) -> None:
    path.write_text(
        json.dumps([e.to_dict() for e in expenses], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def next_id(expenses: list[Expense]) -> int:
    return max((e.id for e in expenses), default=0) + 1


def add_expense(expenses: list[Expense], amount, category: str,
                note: str = "", when: str | None = None) -> Expense:
    try:
        amount = round(float(amount), 2)
    except (TypeError, ValueError):
        raise ValueError(f"amount number hona chahiye, mila: {amount!r}")
    if amount <= 0:
        raise ValueError("amount 0 se bada hona chahiye")

    category = category.strip().lower()
    if category not in CATEGORIES:
        raise ValueError(f"category galat hai. Allowed: {sorted(CATEGORIES)}")

    if when is None:
        when = date.today().isoformat()
    else:
        try:
            when = date.fromisoformat(when).isoformat()
        except ValueError:
            raise ValueError(f"date YYYY-MM-DD format mein chahiye, mila: {when!r}")

    expense = Expense(id=next_id(expenses), amount=amount, category=category,
                      note=note.strip()[:MAX_NOTE_LEN], date=when)
    expenses.append(expense)
    return expense


def delete_expense(expenses: list[Expense], expense_id: int) -> bool:
    for i, e in enumerate(expenses):
        if e.id == expense_id:
            expenses.pop(i)
            return True
    return False


def total(expenses: list[Expense]) -> float:
    return round(sum(e.amount for e in expenses), 2)


def by_category(expenses: list[Expense]) -> dict[str, float]:
    totals: dict[str, float] = {}
    for e in expenses:
        totals[e.category] = round(totals.get(e.category, 0) + e.amount, 2)
    return dict(sorted(totals.items(), key=lambda kv: -kv[1]))


def total_by_day(expenses: list[Expense]) -> dict[str, float]:
    days: dict[str, float] = {}
    for e in expenses:
        days[e.date] = round(days.get(e.date, 0) + e.amount, 2)
    return dict(sorted(days.items(), key=lambda kv: -kv[1]))


def summary(expenses: list[Expense]) -> dict:
    if not expenses:
        return {"count": 0, "total": 0.0, "average": 0.0, "biggest": None, "categories": {}}
    grand = total(expenses)
    return {
        "count": len(expenses),
        "total": grand,
        "average": round(grand / len(expenses), 2),
        "biggest": max(expenses, key=lambda e: e.amount),
        "categories": by_category(expenses),
    }


HEADER = f"{'ID':>3}  {'DATE':<10}  {'CATEGORY':<10}  {'NOTE':<20}  {'AMOUNT':>9}"


def format_table(expenses: list[Expense]) -> str:
    if not expenses:
        return "Koi expense nahi mila."
    lines = [HEADER, "-" * len(HEADER)]
    for e in sorted(expenses, key=lambda x: (x.date, x.id)):
        note = e.note if len(e.note) <= 20 else e.note[:17] + "..."
        lines.append(f"{e.id:>3}  {e.date:<10}  {e.category:<10}  {note:<20}  {e.amount:>9,.2f}")
    lines.append("-" * len(HEADER))
    lines.append(f"{'':>3}  {'':<10}  {'TOTAL':<10}  {'':<20}  {total(expenses):>9,.2f}")
    return "\n".join(lines)


def format_summary(expenses: list[Expense], budget: float | None = None) -> str:
    s = summary(expenses)
    if s["count"] == 0:
        return "Abhi koi expense nahi hai."
    lines = ["=" * 44, "EXPENSE SUMMARY", "=" * 44]
    lines.append(f"entries : {s['count']}")
    lines.append(f"total   : Rs {s['total']:,.2f}")
    lines.append(f"average : Rs {s['average']:,.2f}")
    lines.append(f"biggest : Rs {s['biggest'].amount:,.2f} ({s['biggest'].category})")
    lines.append("-" * 44)
    for cat, amt in s["categories"].items():
        pct = amt / s["total"] * 100
        lines.append(f"  {cat:<10} Rs {amt:>8,.2f}  {pct:>5.1f}%  {'#' * int(pct / 4)}")
    days = total_by_day(expenses)
    if days:
        top_day, top_amt = next(iter(days.items()))
        lines.append(f"sabse mehnga din: {top_day} (Rs {top_amt:,.2f})")
    if budget is not None:
        left = round(budget - s["total"], 2)
        lines.append("-" * 44)
        lines.append(f"budget  : Rs {budget:,.2f}   left: Rs {left:,.2f}")
        lines.append("STATUS  : budget cross ho gaya!" if left < 0 else "STATUS  : budget ke andar ho")
    lines.append("=" * 44)
    return "\n".join(lines)


# ======================= 2) TESTS =======================
class TestAddExpense(unittest.TestCase):
    def setUp(self):
        self.expenses = []

    def test_add_valid(self):
        e = add_expense(self.expenses, 250, "food", "lunch", "2026-11-24")
        self.assertEqual(e.id, 1)
        self.assertEqual(e.amount, 250.0)
        self.assertEqual(len(self.expenses), 1)

    def test_string_amount_rounded(self):
        e = add_expense(self.expenses, "89.567", "food")
        self.assertEqual(e.amount, 89.57)

    def test_ids_increment(self):
        add_expense(self.expenses, 10, "food")
        self.assertEqual(add_expense(self.expenses, 20, "travel").id, 2)

    def test_zero_amount_rejected(self):
        with self.assertRaises(ValueError):
            add_expense(self.expenses, 0, "food")

    def test_negative_amount_rejected(self):
        with self.assertRaises(ValueError):
            add_expense(self.expenses, -50, "food")

    def test_text_amount_rejected(self):
        with self.assertRaises(ValueError):
            add_expense(self.expenses, "abc", "food")

    def test_bad_category_rejected(self):
        with self.assertRaises(ValueError):
            add_expense(self.expenses, 100, "grocery")

    def test_bad_date_rejected(self):
        with self.assertRaises(ValueError):
            add_expense(self.expenses, 100, "food", when="24-11-2026")

    def test_category_normalised(self):
        self.assertEqual(add_expense(self.expenses, 100, "  FOOD ").category, "food")

    def test_long_note_truncated(self):
        self.assertEqual(len(add_expense(self.expenses, 100, "food", "x" * 200).note), MAX_NOTE_LEN)


class TestPersistence(unittest.TestCase):
    def setUp(self):
        self.path = Path(__file__).parent / "test_expenses.json"
        self.path.unlink(missing_ok=True)

    def tearDown(self):
        self.path.unlink(missing_ok=True)

    def test_save_and_load(self):
        expenses = []
        add_expense(expenses, 250, "food", "lunch", "2026-11-24")
        add_expense(expenses, 120, "travel", "auto", "2026-11-25")
        save_expenses(expenses, self.path)
        loaded = load_expenses(self.path)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0].amount, 250.0)

    def test_missing_file_empty(self):
        self.assertEqual(load_expenses(self.path), [])

    def test_corrupt_file_empty(self):
        self.path.write_text("yeh json nahi hai", encoding="utf-8")
        self.assertEqual(load_expenses(self.path), [])

    def test_id_not_reused_after_delete(self):
        expenses = []
        add_expense(expenses, 10, "food")
        add_expense(expenses, 20, "food")
        delete_expense(expenses, 2)
        self.assertEqual(next_id(expenses), 2)


class TestSummaryAndFilters(unittest.TestCase):
    def setUp(self):
        self.expenses = []
        add_expense(self.expenses, 250, "food", "lunch", "2026-11-24")
        add_expense(self.expenses, 700, "bills", "electricity", "2026-11-26")
        add_expense(self.expenses, 120, "travel", "auto", "2026-12-01")

    def test_total(self):
        self.assertEqual(total(self.expenses), 1070.0)

    def test_by_category_sorted(self):
        self.assertEqual(list(by_category(self.expenses).keys())[0], "bills")

    def test_summary_values(self):
        s = summary(self.expenses)
        self.assertEqual(s["count"], 3)
        self.assertEqual(s["biggest"].amount, 700.0)
        self.assertEqual(s["average"], 356.67)

    def test_summary_empty(self):
        self.assertIsNone(summary([])["biggest"])

    def test_total_by_day(self):
        self.assertEqual(next(iter(total_by_day(self.expenses))), "2026-11-26")

    def test_delete_missing(self):
        self.assertFalse(delete_expense(self.expenses, 99))


class TestReport(unittest.TestCase):
    def setUp(self):
        self.expenses = []
        add_expense(self.expenses, 250, "food", "lunch", "2026-11-24")

    def test_empty_table_message(self):
        self.assertIn("Koi expense nahi", format_table([]))

    def test_table_has_total(self):
        table = format_table(self.expenses)
        self.assertIn("TOTAL", table)
        self.assertIn("250.00", table)

    def test_budget_warning(self):
        self.assertIn("budget cross ho gaya", format_summary(self.expenses, budget=200))


# ======================= 3) DEMO =======================
if __name__ == "__main__":
    print("=== DEMO ===")
    expenses = []
    add_expense(expenses, 250, "food", "lunch", "2026-11-24")
    add_expense(expenses, 120, "travel", "auto", "2026-11-25")
    add_expense(expenses, 1499, "shopping", "running shoes", "2026-11-26")
    add_expense(expenses, 700, "bills", "electricity", "2026-11-26")

    print(format_table(expenses))
    print()
    print(format_summary(expenses, budget=2000))

    print("\n=== TESTS ===")
    unittest.main(exit=False, verbosity=1)
