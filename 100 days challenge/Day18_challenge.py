"""Day 18 — JSON (API ka format)

JSON = JavaScript Object Notation. Aaj kal har API (AWS, GitHub, weather, AI models)
data JSON mein bhejti hai. Python mein JSON bilkul dict jaisa dikhta hai.

Chalao: python Day18_challenge.py
"""

import json
from pathlib import Path

BASE = Path(__file__).parent
json_file = BASE / "day18_data.json"

# ---------------- 1) Python dict -> JSON string ----------------
data = {
    "student": "khushiyadav-Dev",
    "day": 18,
    "topics": ["json", "files"],
    "progress": {"completed": 18, "total": 100},
    "is_active": True,
    "certificate": None,          # JSON mein null ban jaata hai
}

text = json.dumps(data, indent=2, ensure_ascii=False)
print("--- json.dumps se ---")
print(text)

# ---------------- 2) JSON string -> Python dict ----------------
parsed = json.loads(text)
print("Type:", type(parsed).__name__)
print("Student:", parsed["student"])
print("Progress:", parsed["progress"]["completed"], "/", parsed["progress"]["total"])
print("Topics:", parsed["topics"])

# ---------------- 3) File mein likhna + padhna ----------------
json_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
print("\nFile likhi:", json_file.name, "| size:", json_file.stat().st_size, "bytes")

loaded = json.loads(json_file.read_text(encoding="utf-8"))
print("File se padha:", loaded["topics"])

# with open + json.dump / json.load bhi chalta hai (bade data ke liye behtar)
with open(json_file, "w", encoding="utf-8") as f:
    json.dump(loaded, f, indent=2, ensure_ascii=False)

with open(json_file, encoding="utf-8") as f:
    again = json.load(f)
print("json.load se:", again["progress"])

# ---------------- 4) Data badalna aur wapas save ----------------
again["progress"]["completed"] = 19
again["topics"].append("datetime")
json_file.write_text(json.dumps(again, indent=2, ensure_ascii=False), encoding="utf-8")

print("\nUpdate ke baad topics:", json.loads(json_file.read_text(encoding="utf-8"))["topics"])

# ---------------- 5) API jaisa nested data (list of dicts) ----------------
api_response = {
    "status": "success",
    "data": [
        {"id": 1, "name": "Khushi", "skills": ["python", "aws"], "active": True},
        {"id": 2, "name": "Aarav", "skills": ["java"], "active": False},
    ],
}

print("\n--- API response jaisa ---")
for user in api_response["data"]:
    status = "active" if user["active"] else "inactive"
    print(f'  {user["id"]}. {user["name"]:<8} {status:<9} skills: {", ".join(user["skills"])}')

active_users = [u for u in api_response["data"] if u["active"]]
print("Active users:", [u["name"] for u in active_users])

# ---------------- 6) JSON ke rules / limits ----------------
print("\n--- Type rules ---")
print("tuple ->", json.dumps({"a": (1, 2)}))          # tuple list ban jaata hai
print("True  ->", json.dumps({"a": True}))            # true (chhote letters)
print("None  ->", json.dumps({"a": None}))            # null

try:
    json.dumps({"a": {1, 2}})                         # set JSON mein nahi jaata
except TypeError as e:
    print("set error:", str(e)[:60])

# ---------------- 7) Kharab JSON ko handle karna ----------------
bad_file = BASE / "day18_bad.json"
bad_file.write_text("{ yeh json nahi hai", encoding="utf-8")

try:
    json.loads(bad_file.read_text(encoding="utf-8"))
except json.JSONDecodeError as e:
    print("\nJSONDecodeError pakda:", e.msg, "| line", e.lineno)

# ---------------- 8) Cleanup ----------------
for path in (json_file, bad_file):
    path.unlink(missing_ok=True)
print("Cleanup ho gaya:", sorted(p.name for p in BASE.glob("day18*.json")) or "koi json nahi")

print("""
================ YAAD RAKHO ================
1. json.dumps() = dict se string | json.loads() = string se dict
2. json.dump() / json.load() = seedha file ke saath
3. indent=2 se readable, ensure_ascii=False se Hindi/emoji theek
4. JSON mein sirf simple types: str, int, float, bool, None, list, dict
5. tuple list ban jaata hai, set/datetime jaate hi nahi
6. JSON ki keys hamesha string hoti hain
7. Kharab JSON par JSONDecodeError aata hai -> try/except lagao
============================================
""")
