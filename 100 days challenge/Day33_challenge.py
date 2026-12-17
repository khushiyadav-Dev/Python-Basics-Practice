"""Day 33 — Type hints aur code quality

Type hints = code mein likhna ki kaunsa type aayega. Python unhe ENFORCE nahi karta,
par inke fayde:
  - code padhne wale ko turant samajh aata hai
  - editor autocomplete deta hai
  - mypy jaise tools galtiyan pehle pakad lete hain

Chalao: python Day33_challenge.py
"""

import inspect
from typing import Callable, Literal, Optional, TypedDict


# ---------------- 1) Basic type hints ----------------
def greet(name: str, times: int = 1) -> str:
    """Naam le kar greeting return karta hai."""
    return (f"Namaste {name}! " * times).strip()


print("1) Basic hints:")
print("  ", greet("khushiyadav-Dev", 2))
print("   annotations:", greet.__annotations__)

# ---------------- 2) Collections ke hints ----------------
def average(numbers: list[float]) -> float:
    return round(sum(numbers) / len(numbers), 2) if numbers else 0.0


def word_count(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for word in text.lower().split():
        counts[word] = counts.get(word, 0) + 1
    return counts


def min_max(numbers: list[int]) -> tuple[int, int]:
    return min(numbers), max(numbers)


print("\n2) Collections:")
print("   average:", average([78.5, 92.0, 65.5]))
print("   word_count:", word_count("python is easy python is fun"))
print("   min_max:", min_max([4, 8, 1, 9]))

# ---------------- 3) Optional / union ----------------
def find_user(user_id: int) -> str | None:        # Python 3.10+
    users = {1: "Khushi", 2: "Aarav"}
    return users.get(user_id)


def find_user_old(user_id: int) -> Optional[str]:  # purana tarika (same matlab)
    return {1: "Khushi"}.get(user_id)


print("\n3) Optional / union:")
print("   find_user(1):", find_user(1), "| find_user(9):", find_user(9))
print("   Optional[str] aur str | None same hain")

# ---------------- 4) Literal, TypedDict, Callable ----------------
Level = Literal["low", "medium", "high"]


def set_priority(level: Level) -> str:
    return f"priority: {level}"


class StudentDict(TypedDict):
    name: str
    marks: list[int]


def total_marks(student: StudentDict) -> int:
    return sum(student["marks"])


def apply(func: Callable[[int], int], value: int) -> int:
    return func(value)


print("\n4) Advanced hints:")
print("   set_priority('high'):", set_priority("high"))
print("   total_marks:", total_marks({"name": "Khushi", "marks": [78, 92]}))
print("   apply(lambda x: x*2, 21):", apply(lambda x: x * 2, 21))

# ---------------- 5) Hints runtime par kuch nahi rokte ----------------
print("\n5) Hints enforce nahi hote:")
print("   greet(123) bhi chal jaata hai ->", greet(123))
print("   Isliye runtime validation alag se likhni padti hai (raise ValueError)")

def greet_safe(name: str, times: int = 1) -> str:
    if not isinstance(name, str) or not isinstance(times, int):
        raise TypeError("name str aur times int hona chahiye")
    return (f"Namaste {name}! " * times).strip()

try:
    greet_safe(123)          # type checker bhi ise pakadta
except TypeError as err:
    print("   greet_safe(123) ->", err)

# ---------------- 6) Signature padhna ----------------
print("\n6) Signature:")
print("  ", inspect.signature(average))
print("  ", inspect.signature(greet_safe))

# ---------------- 7) Code quality ke rules ----------------
print("""
7) Code quality ke 8 rules (jo interviewer dekhta hai):

   1. Naam se matlab pata chale: `total_price`, `is_valid` (na ki `x`, `data2`)
   2. Function chhota rakho (20-30 line) — ek kaam, ek function
   3. Magic number na likho: TAX_RATE = 0.18, phir use karo
   4. Docstring likho: kya karta hai + args + return
   5. Type hints lagao (public functions par kam se kam)
   6. Constants CAPITAL mein: MAX_RETRIES = 3
   7. Duplicate code na chhodo — function banao
   8. Error messages mein kya galat hai + kya expected tha
""")

# ---------------- 8) Tools (install nahi kiye, sirf commands) ----------------
print("""8) Quality tools (project mein ek baar install karke chalate hain):

   pip install ruff mypy
   ruff check .            # style + common bugs (fast)
   ruff format .           # auto formatting (black jaisa)
   mypy file.py            # type hints ki jaanch
   pytest -q               # tests

   GitHub Actions mein ye teen chalane se aapka repo "professional" dikhta hai.
""")

print("""================ YAAD RAKHO ================
1. def f(name: str, age: int) -> str: — parameter aur return type
2. list[int], dict[str, int], tuple[int, int] — collections ke hints
3. str | None (3.10+) ya Optional[str] — "value ya None"
4. Literal["low","high"] — sirf fixed values | TypedDict — dict ka structure
5. Callable[[int], int] — function ka type
6. Hints runtime par check NAHI hote — mypy static check karta hai
7. Public functions par hints lagao; chhoti internal cheezon par zaroorat nahi
8. ruff (style/bugs) + mypy (types) + pytest (tests) = professional setup
============================================
""")
