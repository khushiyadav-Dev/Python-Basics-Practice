"""Day 20 — Regex part 2: groups, finditer, sub, split + asli log parser

Kal pattern dhoondhna seekha. Aaj pattern ke ANDAR ke hisse nikaalenge —
yahi tarika log files, dates aur URLs parse karne mein kaam aata hai.

Chalao: python Day20_challenge.py
"""

import re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).parent

# ---------------- 1) Groups: () se hisse nikaalna ----------------
date_text = "Aaj ki date 2026-12-04 hai"
m = re.search(r"(\d{4})-(\d{2})-(\d{2})", date_text)

print("1) Poora match :", m.group(0))
print("   group(1)    :", m.group(1), "(year)")
print("   group(2)    :", m.group(2), "(month)")
print("   group(3)    :", m.group(3), "(day)")
print("   groups()    :", m.groups())

year, month, day = m.groups()          # unpacking bhi chalti hai
print("   unpacked    :", day, month, year)

# ---------------- 2) Named groups (?P<name>...) ----------------
pattern = r"(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})"
m = re.search(pattern, date_text)
print("\n2) Named groups:", m.groupdict())
print("   m['year']     :", m["year"])

# ---------------- 3) finditer: har match par loop ----------------
print("\n3) finditer:")
for i, match in enumerate(re.finditer(r"\d{4}-\d{2}-\d{2}", "2026-12-01, 2026-12-02, 2026-12-04"), start=1):
    print(f"   match {i}: {match.group()}  (position {match.start()}-{match.end()})")

# ---------------- 4) sub: replace (groups ke saath) ----------------
print("\n4) sub:")
print("   simple :", re.sub(r"\d{4}-\d{2}-\d{2}", "<date>", date_text))
print("   reorder:", re.sub(r"(\d{4})-(\d{2})-(\d{2})", r"\3/\2/\1", date_text))

# ---------------- 5) split: custom separator ----------------
print("\n5) split:", re.split(r"[,;]\s*", "a, b; c,  d"))

# ---------------- 6) flags ----------------
text = "Python\nPYTHON\npython"
print("\n6) flags:")
print("   normal            :", re.findall(r"python", text))
print("   IGNORECASE        :", re.findall(r"python", text, flags=re.IGNORECASE))
print("   MULTILINE + ^     :", re.findall(r"^\w+", text, flags=re.MULTILINE))

# ================= 7) ASLI PROJECT: log parser =================
# CloudWatch / server logs ka format:
# 2026-12-04 09:02:44 ERROR database connection failed
LOG = """2026-12-04 09:00:01 INFO  app started
2026-12-04 09:00:15 INFO  user khushi logged in
2026-12-04 09:01:02 WARNING slow query took 2300ms
2026-12-04 09:02:44 ERROR database connection failed
2026-12-04 09:02:45 INFO  retrying connection
2026-12-04 09:02:50 INFO  database connected
2026-12-04 09:05:10 ERROR timeout calling payment api
2026-12-04 09:06:00 WARNING memory usage 85%
2026-12-04 09:10:30 ERROR database connection failed
2026-12-04 09:15:20 CRITICAL disk space low
2026-12-04 09:16:00 ERROR database connection failed
yeh line format mein nahi hai
"""

log_file = BASE / "day20_app.log"
log_file.write_text(LOG, encoding="utf-8")

LINE_PATTERN = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) "
    r"(?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<level>[A-Z]+)\s+"
    r"(?P<message>.+)"
)

SEVERITY = {"DEBUG": 10, "INFO": 20, "WARNING": 30, "ERROR": 40, "CRITICAL": 50}


def parse_log(lines: list[str]) -> tuple[list[dict], int]:
    """Har line ko dict mein badalta hai. Jo line match na ho, wo skip + count."""
    entries, skipped = [], 0
    for line in lines:
        match = LINE_PATTERN.match(line.strip())
        if not match:
            skipped += 1
            continue
        entries.append(match.groupdict())
    return entries, skipped


entries, skipped = parse_log(log_file.read_text(encoding="utf-8").splitlines())
print(f"\n7) Log parser: {len(entries)} lines parse hui, {skipped} line skip hui")
print("   pehli entry:", entries[0])

# level wise count
levels = Counter(e["level"] for e in entries)
print("\n   level wise:")
for level, count in sorted(levels.items(), key=lambda kv: -kv[1]):
    print(f"     {level:<9}{count:>3}  {'#' * count}")

# error patterns: numbers ko N se replace karke group karo
error_patterns = Counter(
    re.sub(r"\d+", "N", e["message"])
    for e in entries
    if SEVERITY.get(e["level"], 0) >= 40
)
print("\n   top error patterns:")
for msg, count in error_patterns.most_common(3):
    print(f"     {count}x  {msg}")

# per minute errors
errors_per_minute = Counter(e["time"][:5] for e in entries if SEVERITY.get(e["level"], 0) >= 40)
print("\n   errors per minute:", dict(sorted(errors_per_minute.items())))

error_count = sum(c for level, c in levels.items() if SEVERITY.get(level, 0) >= 40)
error_rate = round(error_count / len(entries) * 100, 1)
print(f"\n   error rate: {error_rate}%  ->", "ALERT!" if error_rate > 20 else "healthy")

# ---------------- 8) Cleanup ----------------
log_file.unlink(missing_ok=True)
print("\n8) Cleanup ho gaya:", sorted(p.name for p in BASE.glob("day20*")) or "koi file nahi")

print("""
================ YAAD RAKHO ================
1. ( ) = group. group(1), group(2)... se hisse milte hain
2. (?P<name>...) = named group -> groupdict() se dict
3. finditer = har match ka object (start/end position ke saath)
4. sub mein \\1 \\2 se groups replace mein use hote hain (raw string likho)
5. flags: re.IGNORECASE (case ignore), re.MULTILINE (^ $ har line par)
6. Log parsing ka pattern: ek regex se poora line todna + Counter se ginti
7. Numbers ko re.sub(r"\\d+", "N", msg) se normalize karo, tab similar errors group hote hain
============================================
""")
