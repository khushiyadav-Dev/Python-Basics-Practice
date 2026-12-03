"""Day 19 — Regular Expressions (regex) basics

Regex = text mein pattern dhoondhne ki machine language.
Kaam aata hai: email validate karna, phone number nikaalna, log parse karna,
"kitne numbers hain" ginna, galat format pakadna.

Chalao: python Day19_challenge.py
"""

import re

text = ("Mera number 9876543210 hai aur office ka 011-2345678. "
        "Email: khushi.sharma@gmail.com. Date: 2026-12-03. "
        "Bill Rs 1499.50 tha. #python #cloud")

# ---------------- 1) search: PEHLA match ----------------
match = re.search(r"\d{10}", text)
print("1) search:", match.group() if match else "nahi mila")

# ---------------- 2) findall: SAARE matches ----------------
print("2) findall (saare numbers):", re.findall(r"\d+", text))

# ---------------- 3) match vs fullmatch ----------------
print("3) match 'Mera' se shuru?", bool(re.match(r"Mera", text)))
print("   fullmatch 10 digits?", bool(re.fullmatch(r"\d{10}", "9876543210")))
print("   fullmatch 11 digits?", bool(re.fullmatch(r"\d{10}", "98765432101")))

# ---------------- 4) Character classes ----------------
sample = "abc123 XYZ_!@#"
print("\n4) Character classes:")
print("   \\d  (digit)     :", re.findall(r"\d", sample))
print("   \\w  (word char) :", re.findall(r"\w", sample)[:6], "...")
print("   \\s  (space)     :", len(re.findall(r"\s", sample)), "spaces")
print("   [a-z]           :", re.findall(r"[a-z]+", sample))
print("   [A-Z]           :", re.findall(r"[A-Z]+", sample))
print("   [^a-zA-Z0-9]    :", re.findall(r"[^a-zA-Z0-9]", sample))

# ---------------- 5) Quantifiers (kitni baar) ----------------
print("\n5) Quantifiers:")
print("   a+  :", re.findall(r"a+", "aaa b aa c a"))     # 1 ya zyada
print("   a*  :", re.findall(r"a*", "baa"))               # 0 ya zyada
print("   a?  :", re.findall(r"ab?", "a ab abb"))         # 0 ya 1
print("   \\d{2,4} :", re.findall(r"\d{2,4}", "1 22 333 4444 55555"))

# ---------------- 6) Anchors (shuru/end) ----------------
lines = ["hello world", "world hello", "hello there"]
print("\n6) Anchors:")
print("   ^hello :", [l for l in lines if re.match(r"^hello", l)])
print("   hello$ :", [l for l in lines if re.search(r"hello$", l)])

# ---------------- 7) Real patterns (roz kaam aate hain) ----------------
print("\n7) Real patterns:")
print("   email  :", re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text))
print("   phone  :", re.findall(r"[6-9]\d{9}", text))
print("   date   :", re.findall(r"\d{4}-\d{2}-\d{2}", text))
print("   price  :", re.findall(r"Rs\s?(\d+(?:\.\d{1,2})?)", text))
print("   hashtag:", re.findall(r"#\w+", text))

# ---------------- 8) Validation helpers ----------------
def is_valid_email(value: str) -> bool:
    # ([\w-]+\.)+ se sub.domain.in jaise multi-level domain bhi chalte hain
    pattern = r"^[\w.+-]+@([\w-]+\.)+[a-zA-Z]{2,}$"
    return re.fullmatch(pattern, value) is not None


def is_valid_phone(value: str) -> bool:
    return re.fullmatch(r"[6-9]\d{9}", value) is not None


def is_valid_date(value: str) -> bool:
    return re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])", value) is not None


print("\n8) Validation:")
for email in ["khushi@gmail.com", "khushi@gmail", "khushi@.com", "a.b+c@sub.domain.in"]:
    print(f"   {email:<24} -> {is_valid_email(email)}")
for phone in ["9876543210", "5876543210", "98765"]:
    print(f"   {phone:<24} -> {is_valid_phone(phone)}")
for d in ["2026-12-03", "2026-13-03", "03-12-2026"]:
    print(f"   {d:<24} -> {is_valid_date(d)}")

# ---------------- 9) re.sub (replace) ki jhalak ----------------
masked = re.sub(r"\d{10}", "XXXXXXXXXX", text)
print("\n9) Number hide karke:", masked[:60], "...")

# ---------------- 10) Compile (ek baar banao, baar baar use karo) ----------------
phone_pattern = re.compile(r"[6-9]\d{9}")
print("\n10) compiled pattern:", phone_pattern.findall("call 9876543210 or 9123456780"))

print("""
================ YAAD RAKHO ================
1. Pattern hamesha raw string r"..." mein likho
2. search = pehla match, findall = saare, match = shuru se, fullmatch = poora string
3. \\d digit, \\w word char, \\s space, \\S non-space, [abc] koi ek, [^abc] inke alawa
4. + = 1+, * = 0+, ? = 0 ya 1, {2,4} = 2 se 4 baar
5. ^ = shuru, $ = end, \\b = word boundary
6. Validation ke liye ^...$ ke saath fullmatch use karo
7. Regex test karne ke liye regex101.com best hai
============================================
""")
