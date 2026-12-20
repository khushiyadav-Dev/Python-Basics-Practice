"""Day 36 — Decorators aur Generators

Do advanced (par bahut kaam ke) concepts:
  1) Decorator  — function ke aage-peeche extra kaam chipkana (retry, timer, cache, log)
  2) Generator  — ek-ek value dene wala function (memory bachata hai, bade data ke liye)

Cloud mein dono roz kaam aate hain: retry logic decorator se, aur lakhs rows
process karna generator se.

Chalao: python Day36_challenge.py
"""

import time
from functools import wraps
from itertools import islice


# ================= PART 1: DECORATORS =================
# Decorator = function jo doosre function ko wrap karta hai.

def timer(func):
    """Function kitna time leta hai, print karta hai."""
    @wraps(func)                    # original naam/docstring bachata hai
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = (time.perf_counter() - start) * 1000
        print(f"   [timer] {func.__name__} -> {elapsed:.2f} ms")
        return result
    return wrapper


def debug(func):
    """Arguments aur return value print karta hai."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"   [debug] {func.__name__}(args={args}, kwargs={kwargs})")
        result = func(*args, **kwargs)
        print(f"   [debug] return = {result!r}")
        return result
    return wrapper


@timer
@debug
def slow_sum(n):
    """1 se n tak ka sum."""
    return sum(range(n))


print("1) Decorators (timer + debug):")
print("   result:", slow_sum(200_000))
print("   naam aur docstring safe:", slow_sum.__name__, "|", slow_sum.__doc__)


# ---- Decorator WITH arguments (3 layer) ----
def retry(times=3, delay=0.01, exceptions=(Exception,)):
    """Fail hone par dobara try karta hai — cloud/network calls ke liye zaroori."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as err:
                    last_error = err
                    print(f"   [retry] attempt {attempt} fail: {err}")
                    if attempt < times:
                        time.sleep(delay * attempt)     # backoff
            raise RuntimeError(f"{times} attempts ke baad bhi fail: {last_error}")
        return wrapper
    return decorator


attempts = {"count": 0}


@retry(times=3, delay=0.01)
def flaky_api():
    attempts["count"] += 1
    if attempts["count"] < 3:
        raise ConnectionError("network timeout")
    return "data mil gaya"


print("\n2) Decorator with arguments (retry):")
print("   result:", flaky_api())


# ---- Memoize (cache) decorator ----
def cache(func):
    store = {}
    @wraps(func)
    def wrapper(n):
        if n not in store:
            print(f"   [cache] calculate ho raha hai: {n}")
            store[n] = func(n)
        return store[n]
    return wrapper


@cache
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)


print("\n3) Cache decorator:")
print("   fib(10) =", fib(10))
print("   fib(10) dobara =", fib(10), "<- cache se, calculate nahi hua")


# ================= PART 2: GENERATORS =================
def countdown(n):
    """yield wala function = generator. Ek-ek value deta hai."""
    print("   [gen] shuru")
    while n > 0:
        yield n
        n -= 1
    print("   [gen] khatam")


print("\n4) Generator basics:")
for value in countdown(3):
    print("   mila:", value)

# manual next()
gen = countdown(2)
print("   next:", next(gen))
print("   next:", next(gen))
try:
    next(gen)
except StopIteration:
    print("   StopIteration — generator khatam")

# ---- Memory ka farak ----
print("\n5) Memory:")
big_list = [i * i for i in range(200_000)]
big_gen = (i * i for i in range(200_000))
print("   list size     :", f"{big_list.__sizeof__():,}", "bytes")
print("   generator size:", f"{big_gen.__sizeof__():,}", "bytes")
del big_list, big_gen

# ---- Bade file ko line by line padhna (real use) ----
def read_lines(path):
    """Poora file memory mein load nahi hota — ek-ek line aati hai."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield line


# ---- Generator pipeline (chain) ----
def numbers(limit):
    for i in range(1, limit + 1):
        yield i


def evens(stream):
    for n in stream:
        if n % 2 == 0:
            yield n


def squares(stream):
    for n in stream:
        yield n * n


print("\n6) Generator pipeline:")
pipeline = squares(evens(numbers(20)))
print("   even squares 1-20:", list(pipeline))

# ---- Infinite generator + islice ----
def fibonacci():
    a, b = 0, 1
    while True:                 # infinite — par memory nahi badhti
        yield a
        a, b = b, a + b


print("\n7) Infinite generator (islice se limit):")
print("   pehle 10 fib:", list(islice(fibonacci(), 10)))

# ---- sum/max/any generator ke saath ----
print("\n8) Generator + built-ins:")
print("   sum of squares 1-10:", sum(n * n for n in range(1, 11)))
print("   koi 90 se bada?", any(n > 90 for n in range(1, 100)))
print("   sab positive?", all(n > 0 for n in [-1, 2, 3]))

print("""================ YAAD RAKHO ================
1. Decorator = function jo function leta hai aur naya function deta hai
2. @decorator syntax = func = decorator(func) ka shortcut
3. wrapper mein *args, **kwargs rakho — koi bhi function wrap ho sake
4. @wraps(func) lagao, warna naam/docstring kho jaate hain
5. Decorator with arguments = 3 layer (factory -> decorator -> wrapper)
6. Decorator ke use: retry, timer, cache, log, auth
7. yield wala function generator hai — call par turant nahi chalta
8. Generator memory bachata hai (200k list vs 200 bytes) — bade data ke liye
9. Generator ek baar chalta hai; dobara chahiye to naya banao
10. Pipeline: squares(evens(numbers(20))) — ek ka output doosre ka input
============================================
""")
