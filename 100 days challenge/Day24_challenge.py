"""Day 24 — Error handling (try/except, raise, custom exceptions)

Error aana normal hai. Farak ye hai ki program CRASH hota hai ya error ko
sambhal ke aage badhta hai. Cloud mein ek crash = failed job, isliye ye zaroori hai.

Chalao: python Day24_challenge.py
"""

# ---------------- 1) Bina handling: program crash ----------------
print("1) Bina try/except:")
try:
    result = 10 / 0
except ZeroDivisionError as err:
    print("   ZeroDivisionError pakda:", err)

# ---------------- 2) Specific exception, message ke saath ----------------
print("\n2) Specific exceptions:")
for value in ["42", "abc", "3.7"]:
    try:
        number = int(value)
        print(f"   int({value!r}) = {number}")
    except ValueError as err:
        print(f"   int({value!r}) -> ValueError: {err}")

# ---------------- 3) Ek se zyada except blocks ----------------
def safe_divide(a, b):
    try:
        return round(a / b, 2)
    except ZeroDivisionError:
        return "b zero nahi ho sakta"
    except TypeError:
        return "dono numbers hone chahiye"

print("\n3) Multiple except:")
print("   safe_divide(10, 2)  =", safe_divide(10, 2))
print("   safe_divide(10, 0)  =", safe_divide(10, 0))
print("   safe_divide(10, 'a')=", safe_divide(10, "a"))

# ---------------- 4) Kai exceptions ek saath ----------------
print("\n4) Tuple se ek saath:")
data = {"a": 1}
items = [1, 2]
for action in ["dict", "list"]:
    try:
        if action == "dict":
            print("   ", data["missing"])
        else:
            print("   ", items[10])
    except (KeyError, IndexError) as err:
        print(f"   {action} -> {type(err).__name__}: {err}")

# ---------------- 5) else aur finally ----------------
print("\n5) else / finally:")
def parse_age(text):
    try:
        age = int(text)
    except ValueError:
        print(f"   {text!r} -> number nahi hai")
        return None
    else:
        print(f"   {text!r} -> theek hai ({age})")
        return age
    finally:
        print("   --- finally hamesha chalta hai ---")

parse_age("21")
parse_age("abc")

# ---------------- 6) raise: khud error uthana ----------------
print("\n6) raise:")
def set_age(age):
    if not isinstance(age, int):
        raise TypeError("age int hona chahiye")
    if not 0 < age < 120:
        raise ValueError(f"age 1-119 ke beech hona chahiye, mila: {age}")
    return age

for value in [21, 150, "21"]:
    try:
        print(f"   set_age({value!r}) =", set_age(value))
    except (ValueError, TypeError) as err:
        print(f"   set_age({value!r}) -> {type(err).__name__}: {err}")

# ---------------- 7) Custom exceptions ----------------
print("\n7) Custom exceptions:")

class AppError(Exception):
    """App ke saare errors ka base."""

class InsufficientFunds(AppError):
    def __init__(self, balance, amount):
        self.balance = balance
        self.amount = amount
        super().__init__(f"Balance {balance} hai, {amount} nikalna hai — kam hai")

class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("amount 0 se bada hona chahiye")
        if amount > self.balance:
            raise InsufficientFunds(self.balance, amount)
        self.balance -= amount
        return self.balance

acc = Account("khushiyadav-Dev", 1000)
print("   withdraw(300) ->", acc.withdraw(300))
for bad in [5000, -50]:
    try:
        acc.withdraw(bad)
    except InsufficientFunds as err:
        print(f"   withdraw({bad}) -> InsufficientFunds: {err}")
    except ValueError as err:
        print(f"   withdraw({bad}) -> ValueError: {err}")

# base class se sab pakadna
try:
    acc.withdraw(99999)
except AppError as err:
    print("   AppError se pakda:", type(err).__name__)

# ---------------- 8) Retry pattern (cloud mein bahut common) ----------------
print("\n8) Retry with backoff:")
import time

def flaky_api_call(attempt):
    """Pehli 2 baar fail hota hai, teesri baar kaam karta hai."""
    if attempt < 3:
        raise ConnectionError(f"network fail (attempt {attempt})")
    return "data mil gaya"

def call_with_retry(func, attempts=3, delay=0.01):
    last_error = None
    for i in range(1, attempts + 1):
        try:
            return func(i)
        except ConnectionError as err:
            last_error = err
            print(f"   attempt {i} fail: {err}")
            if i < attempts:
                time.sleep(delay * i)      # backoff: 1x, 2x, 3x
    raise RuntimeError(f"{attempts} attempts ke baad fail: {last_error}")

print("   result:", call_with_retry(flaky_api_call))

# ---------------- 9) Common exceptions (yaad rakho) ----------------
print("""
9) Common exceptions:
   ValueError        -> galat value (int("abc"))
   TypeError         -> galat type ("7" + 1)
   KeyError          -> dict mein key nahi
   IndexError        -> list ka index bahar
   ZeroDivisionError -> zero se divide
   FileNotFoundError -> file nahi mili
   JSONDecodeError   -> JSON kharab
   ConnectionError   -> network problem
   AttributeError    -> object ke paas wo method/attribute nahi
""")

print("""================ YAAD RAKHO ================
1. try = risky code, except = error sambhalna, else = success, finally = cleanup
2. Khali `except:` kabhi na likho — asli bug bhi chhup jaate hain
3. Specific exception pehle, Exception sabse aakhir
4. raise ValueError("message") se khud error uthao — caller ko saaf batata hai
5. Custom exception base class banao (AppError) taaki sab ek saath pakde ja sakein
6. assert sirf debugging ke liye (python -O se hat jaata hai)
7. Retry + backoff: network calls ke liye zaroori (3 attempts, badhti delay)
8. Error message mein kya galat hai + kya expected tha — dono likho
============================================
""")
