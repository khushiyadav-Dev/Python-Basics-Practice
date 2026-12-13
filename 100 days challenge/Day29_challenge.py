"""Day 29 — Inheritance (parent class se child class)

Inheritance = ek class doosri class ke saare methods/attributes le leti hai.
Cloud mein ye perfect fit hai: har resource ka naam, region, tags common hai —
par bucket, server aur database ke apne kaam hain.

Chalao: python Day29_challenge.py
"""

# ---------------- 1) Basic inheritance ----------------
class Animal:
    """Parent class (base class)."""

    def __init__(self, name, sound):
        self.name = name
        self.sound = sound

    def speak(self):
        return f"{self.name} bolta hai: {self.sound}"

    def eat(self):
        return f"{self.name} khana kha raha hai"


class Dog(Animal):                 # Dog Animal se inherit karta hai
    def fetch(self):               # apna naya method
        return f"{self.name} ball le aaya"


class Cat(Animal):
    def scratch(self):
        return f"{self.name} ne kharocha"


tommy = Dog("Tommy", "bhow bhow")
kitty = Cat("Kitty", "meow")

print("1) Inheritance:")
print("  ", tommy.speak())        # parent ka method
print("  ", tommy.eat())          # parent ka method
print("  ", tommy.fetch())        # apna method
print("  ", kitty.speak())
print("  ", kitty.scratch())

# ---------------- 2) isinstance / issubclass ----------------
print("\n2) Type check:")
print("   isinstance(tommy, Dog)  :", isinstance(tommy, Dog))
print("   isinstance(tommy, Animal):", isinstance(tommy, Animal), "<- parent bhi True")
print("   isinstance(kitty, Dog)  :", isinstance(kitty, Dog))
print("   issubclass(Dog, Animal) :", issubclass(Dog, Animal))
print("   Dog ka MRO:", [c.__name__ for c in Dog.__mro__])

# ---------------- 3) super() + apne attributes ----------------
class CloudResource:
    """Base class: sab resources mein ye cheezein common hain."""

    def __init__(self, name, region="ap-south-1", tags=None):
        self.name = name
        self.region = region
        self.tags = dict(tags or {})

    def monthly_cost(self):
        return 0.0                       # child override karega

    def describe(self):
        return f"{self.__class__.__name__} '{self.name}' in {self.region}"

    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name!r}, region={self.region!r})"


class S3Bucket(CloudResource):
    def __init__(self, name, region="ap-south-1", storage_gb=0, tags=None):
        super().__init__(name, region, tags)      # parent ka __init__ call
        self.storage_gb = storage_gb

    def monthly_cost(self):                        # override
        return round(self.storage_gb * 0.023, 2)   # $0.023 per GB

    def describe(self):
        base = super().describe()                  # parent ka version bhi use karo
        return f"{base} | {self.storage_gb} GB | ${self.monthly_cost()}/month"


class EC2Instance(CloudResource):
    def __init__(self, name, instance_type="t3.micro", hours=730, region="ap-south-1", tags=None):
        super().__init__(name, region, tags)
        self.instance_type = instance_type
        self.hours = hours

    def monthly_cost(self):
        rates = {"t3.micro": 0.0104, "t3.medium": 0.0416, "m5.large": 0.096}
        return round(rates.get(self.instance_type, 0.05) * self.hours, 2)

    def stop(self):
        self.hours = 0
        return f"{self.name} stopped"


class Database(CloudResource):
    def __init__(self, name, engine="postgres", size_gb=20, region="ap-south-1", tags=None):
        super().__init__(name, region, tags)
        self.engine = engine
        self.size_gb = size_gb

    def monthly_cost(self):
        return round(self.size_gb * 0.115, 2)


print("\n3) Real inheritance:")
resources = [
    S3Bucket("khushi-data", storage_gb=120, tags={"owner": "khushiyadav-Dev"}),
    EC2Instance("web-server", instance_type="t3.medium"),
    Database("app-db", engine="postgres", size_gb=50),
]

for r in resources:
    print("  ", r.describe())

total = round(sum(r.monthly_cost() for r in resources), 2)
print("\n   Total monthly cost: $", total)

# ---------------- 4) Parent ke methods sab par kaam karte hain ----------------
print("\n4) Common methods (parent se mile):")
print("   region:", [r.region for r in resources])
print("   tags of bucket:", resources[0].tags)

# ---------------- 5) Ek naya resource add karna (purana code nahi badla) ----------------
class LoadBalancer(CloudResource):
    def monthly_cost(self):
        return 18.25

resources.append(LoadBalancer("app-lb"))
print("\n5) Naya class add kiya, loop wahi raha:")
print("  ", resources[-1].describe())
print("   naya total: $", round(sum(r.monthly_cost() for r in resources), 2))

# ---------------- 6) isinstance se alag behaviour ----------------
print("\n6) isinstance se alag kaam:")
for r in resources:
    if isinstance(r, EC2Instance):
        print("  ", r.stop())
    elif isinstance(r, S3Bucket):
        print(f"   {r.name}: {r.storage_gb} GB storage")

print("""================ YAAD RAKHO ================
1. class Child(Parent): — child ko parent ke saare methods mil jaate hain
2. super().__init__(...) — parent ka constructor call karo, warna parent ke attributes nahi banenge
3. Same naam ka method likhna = overriding; super().method() se parent ka version bhi milta hai
4. isinstance(obj, Parent) child object par bhi True hota hai
5. Inheritance "is-a" ke liye: S3Bucket IS A CloudResource. "has-a" ke liye composition better
6. Common code parent mein, alag behaviour child mein — naya type add karne par purana code nahi badalta
7. 4-5 level se gehri inheritance se bacho, samajhna mushkil ho jaata hai
============================================
""")
