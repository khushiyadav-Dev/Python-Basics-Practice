"""Day 21 — datetime (dates, time, difference, formatting)

Dates har jagah chahiye: log timestamps, report periods, "kitne din baaki",
"kitne din pehle", age, expiry. Python ka datetime module ye sab deta hai.

Chalao: python Day21_challenge.py
"""

from datetime import date, datetime, timedelta

# ---------------- 1) Aaj ki date aur abhi ka time ----------------
today = date.today()
now = datetime.now()

print("1) Aaj ki date :", today)
print("   Abhi        :", now.strftime("%d-%m-%Y %H:%M:%S"))

# ---------------- 2) Hisse nikaalna ----------------
print("\n2) Hisse:")
print("   year   :", today.year)
print("   month  :", today.month)
print("   day    :", today.day)
print("   weekday:", today.strftime("%A"), "(0=Monday ... 6=Sunday)")
print("   iso    :", today.isoformat())          # YYYY-MM-DD

# ---------------- 3) Formatting (strftime) ----------------
print("\n3) Formatting (strftime):")
print("   %d/%m/%Y   :", now.strftime("%d/%m/%Y"))
print("   %d-%b-%Y   :", now.strftime("%d-%b-%Y"))
print("   12 hour    :", now.strftime("%I:%M %p"))
print("   poora      :", now.strftime("%A, %d %B %Y, %I:%M %p"))

# ---------------- 4) String se date banana (strptime) ----------------
print("\n4) Parsing (strptime):")
parsed = datetime.strptime("05-12-2026", "%d-%m-%Y")
print("   '05-12-2026' ->", parsed, "| type:", type(parsed).__name__)
print("   sirf date    ->", parsed.date())

iso_date = date.fromisoformat("2026-12-05")      # YYYY-MM-DD ke liye shortcut
print("   fromisoformat:", iso_date)

# ---------------- 5) timedelta: aage / peeche ----------------
print("\n5) timedelta:")
print("   7 din baad      :", today + timedelta(days=7))
print("   2 hafte pehle   :", today - timedelta(weeks=2))
print("   3 ghante baad   :", (now + timedelta(hours=3)).strftime("%H:%M"))

# ---------------- 6) Do dates ka difference ----------------
start = date(2026, 11, 17)        # challenge shuru
diff = today - start
print("\n6) Difference:")
print("   shuru se aaj tak:", diff.days, "din")
print("   hafte           :", diff.days // 7, "hafte", diff.days % 7, "din")

# ---------------- 7) Asli use: 100-day challenge tracker ----------------
print("\n7) Challenge tracker:")
CHALLENGE_START = date(2026, 11, 17)
TOTAL_DAYS = 100

day_number = (today - CHALLENGE_START).days + 1
days_left = TOTAL_DAYS - day_number
progress = min(round(day_number / TOTAL_DAYS * 100, 1), 100.0)
bar = "#" * int(progress / 5) + "." * (20 - int(progress / 5))

print(f"   Day {day_number}/{TOTAL_DAYS}")
print(f"   {bar} {progress}%")
print(f"   bache hue din: {max(days_left, 0)}")
print(f"   khatam hogi  : {(CHALLENGE_START + timedelta(days=TOTAL_DAYS - 1)).strftime('%d %B %Y')}")

# ---------------- 8) Age nikalna ----------------
birth = date(2005, 6, 14)
years = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
print("\n8) Age (approx exact):", years, "years")

# ---------------- 9) Mahine ki shuruaat aur aakhir ----------------
first_day = today.replace(day=1)
next_month = (first_day + timedelta(days=32)).replace(day=1)
last_day = next_month - timedelta(days=1)
print("\n9) Is mahina:", first_day, "se", last_day, "tak")

# ---------------- 10) Report period (last 7 days) ----------------
week_ago = today - timedelta(days=6)
print("\n10) Last 7 days report period:", week_ago.isoformat(), "to", today.isoformat())

# ---------------- 11) Log timestamp format ----------------
print("\n11) Log line ke liye timestamp:", now.strftime("%Y-%m-%d %H:%M:%S"))

# ---------------- 12) Age check / expiry (validation) ----------------
def is_expired(expiry_str: str) -> bool:
    expiry = date.fromisoformat(expiry_str)
    return expiry < today

print("\n12) Expiry check:")
for exp in ["2026-11-01", "2027-01-01"]:
    print(f"   {exp} expired? {is_expired(exp)}")

# ---------------- 13) Warning: timezone ----------------
print("""
13) Timezone note:
   datetime.now() = "naive" (timezone nahi hota). Server/cloud logs mein
   timezone zaroori hai. Uske liye:
       from datetime import datetime, timezone
       datetime.now(timezone.utc)          # UTC time
       from zoneinfo import ZoneInfo
       datetime.now(ZoneInfo("Asia/Kolkata"))
""")

print("""================ YAAD RAKHO ================
1. date.today() = aaj ki date, datetime.now() = date + time
2. strftime() = date se string, strptime() = string se date
3. Codes: %Y (2026) %m (12) %d (05) %H (hour) %M (minute) %S %A (Friday) %b (Dec)
4. timedelta(days=7) se aage/peeche jao
5. Do dates ka difference = timedelta, .days se din
6. date.fromisoformat("2026-12-05") sabse aasan parsing hai
7. Production mein timezone (UTC) ke saath kaam karo
============================================
""")
