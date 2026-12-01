"""Day 17 — CSV files (Excel jaisa data)

CSV = Comma Separated Values. Ek simple text file jisme har line ek row hoti hai
aur values comma se alag hoti hain. Excel/Google Sheets isi ko khol sakte hain.

Chalao: python Day17_challenge.py
"""

import csv
from pathlib import Path

BASE = Path(__file__).parent
csv_file = BASE / "day17_students.csv"

# ---------------- 1) CSV banana (likhna) ----------------
# Pehli row HEADER hoti hai (column ke naam), uske baad data.
rows = [
    ["name", "subject", "marks", "city"],
    ["Aarav", "Python", 88, "Delhi"],
    ["Diya", "Python", 95, "Mumbai"],
    ["Kabir", "Python", 71, "Pune"],
    ["Meera", "Python", 64, "Delhi"],
    ["Rohan", "Python", 39, "Jaipur"],
]

with open(csv_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerows(rows)          # saari rows ek saath likho

print("CSV bana:", csv_file.name, "| size:", csv_file.stat().st_size, "bytes")
print("\n--- File kaisi dikhti hai ---")
print(csv_file.read_text(encoding="utf-8"))

# ---------------- 2) Padhna: csv.reader (list of lists) ----------------
with open(csv_file, newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    data = list(reader)

print("--- csv.reader se ---")
print("Total rows:", len(data))
for row in data:
    print(row)

# ---------------- 3) Padhna: DictReader (BEST tarika) ----------------
# Header khud keys ban jaata hai — isliye index yaad rakhne ki zaroorat nahi
with open(csv_file, newline="", encoding="utf-8") as f:
    students = list(csv.DictReader(f))

print("\n--- DictReader se ---")
print("Pehla record:", students[0])
print("Naam:", students[0]["name"], "| Marks:", students[0]["marks"])
print("Marks ka type:", type(students[0]["marks"]).__name__, "<- CSV se sab STRING aata hai")

# ---------------- 4) Number banana + calculation ----------------
for s in students:
    s["marks"] = int(s["marks"])        # string -> int

total = sum(s["marks"] for s in students)
average = round(total / len(students), 2)

print("\n--- Report ---")
print(f"{'Name':<8}{'Marks':>6}{'Grade':>7}")
print("-" * 21)
for s in students:
    grade = "A" if s["marks"] >= 85 else "B" if s["marks"] >= 60 else "C"
    print(f"{s['name']:<8}{s['marks']:>6}{grade:>7}")
print("-" * 21)
print(f"total={total}  average={average}  highest={max(s['marks'] for s in students)}")

# ---------------- 5) Filter: sirf pass wale ----------------
passed = [s for s in students if s["marks"] >= 40]
print("\nPass hue:", [s["name"] for s in passed])
print("Fail hue:", [s["name"] for s in students if s["marks"] < 40])

# ---------------- 6) Naya CSV banana: DictWriter ----------------
topper_file = BASE / "day17_toppers.csv"
with open(topper_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["name", "marks", "city"],
                            extrasaction="ignore")   # extra keys (subject) skip ho jayengi
    writer.writeheader()                    # header line
    writer.writerows(passed)                # dict ki list

print("\n--- Naya CSV (sirf pass wale) ---")
print(topper_file.read_text(encoding="utf-8"))

# ---------------- 7) City wise average (grouping) ----------------
city_totals = {}
for s in students:
    city = s["city"]
    city_totals.setdefault(city, []).append(s["marks"])

print("--- City wise average ---")
for city, marks in sorted(city_totals.items()):
    print(f"  {city:<8} avg={sum(marks) / len(marks):>5.1f}  students={len(marks)}")

# ---------------- 8) File na mile to ----------------
missing = BASE / "yeh_csv_nahi_hai.csv"
try:
    with open(missing, newline="", encoding="utf-8") as f:
        list(csv.reader(f))
except FileNotFoundError:
    print("\nError pakda: CSV file nahi mili ->", missing.name)

# ---------------- 9) Cleanup ----------------
for path in (csv_file, topper_file):
    path.unlink(missing_ok=True)
print("Cleanup ho gaya:", sorted(p.name for p in BASE.glob("day17*.csv")) or "koi csv nahi")

print("""
================ YAAD RAKHO ================
1. CSV se padhi hui SAB values string hoti hain -> int()/float() karo
2. DictReader sabse aasan hai: header hi keys ban jaata hai
3. newline="" likhna zaroori hai, warna Windows par extra khali lines aati hain
4. DictWriter + writeheader() se dict ki list CSV mein jaati hai
5. Excel mein kholna ho to utf-8-sig use karo (Hindi akshar theek dikhein)
6. Bada data (lakhs rows) -> pandas.read_csv() (aage seekhenge)
============================================
""")
