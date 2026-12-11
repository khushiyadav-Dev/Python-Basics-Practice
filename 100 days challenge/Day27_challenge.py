"""Day 27 — OOP basics: class aur object

Class = blueprint (design/naksha). Object = us blueprint se bani cheez.
Jaise "car ka design" ek class hai, aur aapki gaadi ek object.

Kyun zaroori: data aur uske kaam ko ek jagah rakhta hai. Dict mein data rakhte the,
par usko chalane wale functions alag pade rehte the. Class dono ko jod deti hai.

Chalao: python Day27_challenge.py
"""

# ---------------- 1) Pehli class ----------------
class Dog:
    """Ek kutta — naam, breed aur bhaunkna."""

    # Class attribute: SAB objects ke liye same
    species = "Canis familiaris"

    def __init__(self, name, breed):
        # __init__ = constructor: object banate waqt chalta hai
        self.name = name        # instance attribute (har object ka apna)
        self.breed = breed

    def speak(self):
        """Method — class ke andar ka function."""
        return f"{self.name} bolta hai: Bhow bhow!"

    def describe(self):
        return f"{self.name} ({self.breed}) — species: {self.species}"


tommy = Dog("Tommy", "Labrador")
kitty = Dog("Sheru", "Indie")

print("1) Pehla object:")
print("  ", tommy.describe())
print("  ", tommy.speak())
print("   type:", type(tommy).__name__)
print("   isinstance(tommy, Dog):", isinstance(tommy, Dog))

# ---------------- 2) Har object ka data alag ----------------
print("\n2) Do objects, alag data:")
print("   tommy.name:", tommy.name, "| kitty.name:", kitty.name)
tommy.name = "Tommy Jr"
print("   naam badalne ke baad -> tommy:", tommy.name, "| kitty:", kitty.name)

# ---------------- 3) self kya hai ----------------
print("\n3) self:")
print("   tommy ka id   :", id(tommy))
print("   kitty ka id   :", id(kitty))
print("   Method chalane par self = wahi object jispar chalao")
print("   tommy.speak()  ->", tommy.speak())
print("   kitty.speak()  ->", kitty.speak())

# ---------------- 4) Instance vs class attribute ----------------
print("\n4) Instance vs class attribute:")
print("   Dog.species :", Dog.species)
print("   tommy.__dict__:", tommy.__dict__)      # sirf instance attributes
Dog.species = "Canis lupus familiaris"       # class se badla -> sab par asar
print("   class badalne ke baad kitty.species:", kitty.species)

# ---------------- 5) Asli use: cloud resource ki class ----------------
class S3Bucket:
    """Ek S3 bucket ka simple model — cloud mein aise objects bante hain."""

    provider = "AWS"

    def __init__(self, name, region="ap-south-1"):
        self.name = name
        self.region = region
        self.objects = []          # list of dicts

    def upload(self, key, size_mb):
        if any(o["key"] == key for o in self.objects):
            raise ValueError(f"'{key}' pehle se hai")
        if size_mb <= 0:
            raise ValueError("size 0 se bada hona chahiye")
        self.objects.append({"key": key, "size_mb": size_mb})
        return f"uploaded {key} ({size_mb} MB)"

    def list_objects(self):
        return [o["key"] for o in self.objects]

    def total_size_mb(self):
        return round(sum(o["size_mb"] for o in self.objects), 2)

    def __str__(self):
        # print(bucket) karne par ye dikhta hai
        return f"s3://{self.name} ({self.region}) — {len(self.objects)} objects, {self.total_size_mb()} MB"


bucket = S3Bucket("khushi-data", "ap-south-1")
print("\n5) Cloud example:")
print("  ", bucket.upload("sales/2026-12.csv", 12.5))
print("  ", bucket.upload("logs/app.log", 3.2))
print("  ", bucket.upload("images/logo.png", 0.8))

print("   objects:", bucket.list_objects())
print("   total size:", bucket.total_size_mb(), "MB")
print("   print(bucket):", bucket)

try:
    bucket.upload("logs/app.log", 1.0)
except ValueError as err:
    print("   Error:", err)

# ---------------- 6) Do bucket alag alag ----------------
bucket2 = S3Bucket("backup-data", "us-east-1")
bucket2.upload("backup.zip", 100)
print("\n6) Do objects:")
print("  ", bucket)
print("  ", bucket2)
print("   bucket.objects aur bucket2.objects alag hain:",
      bucket.objects is not bucket2.objects)

# ---------------- 7) Class ke andar kya hai ----------------
print("\n7) Class ke andar:")
print("   methods:", [m for m in dir(S3Bucket) if not m.startswith("_")])
print("   docstring:", S3Bucket.__doc__)

print("""================ YAAD RAKHO ================
1. class Naam:  — naam CamelCase mein (S3Bucket, BankAccount)
2. __init__(self, ...) = constructor, object banate waqt values set karta hai
3. self = wahi object jispar method chal raha hai (pehla parameter hamesha)
4. Instance attribute (self.x) har object ka apna; class attribute sab ka common
5. Method ke andar doosre method ko self.method() se call karo
6. isinstance(obj, Class) se type check (type() se better)
7. __str__ se print(obj) sundar dikhta hai
8. obj.__dict__ se object ke apne attributes dikhte hain
============================================
""")
