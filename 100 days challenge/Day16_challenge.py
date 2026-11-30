"""Day 16 — Files padhna aur likhna (pathlib)

Program band hone par data khatam ho jaata hai. File mein likhne se data
save rehta hai — yahi se aage JSON, CSV aur logs shuru hote hain.

Chalao: python Day16_challenge.py
"""

from pathlib import Path

# ---------------- 1) Path banana ----------------
# __file__ = is script ka path. .parent = uska folder.
BASE = Path(__file__).parent
print("Script is folder mein hai:", BASE.name)

notes = BASE / "day16_notes.txt"        # / se path jodte hain (Windows/Mac dono par chalta hai)
print("Nayi file ka path:", notes.name)

# ---------------- 2) Likhna (write) ----------------
# write_text purana content DELETE karke naya likhta hai
notes.write_text("Pehli line\nDoosri line\n", encoding="utf-8")
print("\nFile likh di, size:", notes.stat().st_size, "bytes")

# ---------------- 3) Append (purane ke baad jodna) ----------------
with open(notes, "a", encoding="utf-8") as f:      # "a" = append
    f.write("Teesri line (append se)\n")
print("Append ke baad size:", notes.stat().st_size, "bytes")

# ---------------- 4) Poora file padhna ----------------
content = notes.read_text(encoding="utf-8")
print("\n--- File ka content ---")
print(content)
print("Total characters:", len(content))

# ---------------- 5) Line by line padhna ----------------
lines = content.splitlines()          # lines ki list (newline hat jaata hai)
print("\nTotal lines:", len(lines))
for number, line in enumerate(lines, start=1):
    print(f"  {number}: {line}")

# ---------------- 6) Words count ----------------
words = content.split()               # space/newline par todta hai
print("\nTotal words:", len(words))

# ---------------- 7) with open + readlines ----------------
with open(notes, encoding="utf-8") as f:
    raw_lines = f.readlines()         # har line newline ke saath aati hai
print("readlines se:", len(raw_lines), "lines | pehli line:", repr(raw_lines[0]))

# ---------------- 8) File ki info ----------------
print("\nNaam:", notes.name)
print("Suffix:", notes.suffix)
print("Size:", notes.stat().st_size, "bytes")
print("Exists?", notes.exists())

# ---------------- 9) File na mile to kya hota hai ----------------
missing = BASE / "yeh_file_nahi_hai.txt"
try:
    missing.read_text(encoding="utf-8")
except FileNotFoundError as err:
    print("\nError pakda:", err.filename, "-> file nahi mili")

# ---------------- 10) Real use: report file banana ----------------
marks = {"Python": 88, "Maths": 92, "English": 65}

report_lines = ["MARKS REPORT", "=" * 24]
for subject, mark in marks.items():
    report_lines.append(f"{subject:<10} {mark:>3}")
report_lines.append("=" * 24)
report_lines.append(f"Average    {sum(marks.values()) / len(marks):>6.2f}")

report = BASE / "day16_report.txt"
report.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

print("\n--- Report file ---")
print(report.read_text(encoding="utf-8"))

# ---------------- 11) Folder ki files dhoondhna ----------------
print("Is folder ki day16 files:", sorted(p.name for p in BASE.glob("day16*.txt")))

# ---------------- 12) Cleanup ----------------
# Seekhne ki file thi, isliye delete kar rahe hain — repo saaf rehti hai.
for path in (notes, report):
    path.unlink(missing_ok=True)
print("Cleanup ke baad:", sorted(p.name for p in BASE.glob("day16*.txt")) or "koi file nahi")

print("""
================ YAAD RAKHO ================
1. "w" = naya likho (purana mit jaata hai), "a" = jod do, "r" = padho
2. with open(...) block file ko khud band karta hai
3. encoding="utf-8" hamesha likho (Hindi/emoji ke liye zaroori)
4. Path(__file__).parent se path har computer par sahi rehta hai
5. File na mile to FileNotFoundError aata hai — try/except se handle karo
6. read_text() chhote file ke liye, bade file ke liye line by line padho
============================================
""")
