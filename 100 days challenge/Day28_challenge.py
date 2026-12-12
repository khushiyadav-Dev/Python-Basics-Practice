"""Day 28 — __init__ deep dive aur method design

Kal class aur object bane. Aaj seekhenge:
  - __init__ mein validation kaise karein
  - method chaining (r1.tag().enable() jaisa)
  - private helper methods (_naam)
  - instance vs class attribute ka asli farak
  - mutable attribute ka khatra

Chalao: python Day28_challenge.py
"""

import re


class CloudResource:
    """Ek cloud resource (bucket, server, database) ka model."""

    # Class attribute: SAB objects ke liye ek hi
    _count = 0
    allowed_regions = ("ap-south-1", "us-east-1", "eu-west-1")

    def __init__(self, name, kind="bucket", region="ap-south-1", tags=None):
        # ---- validation __init__ mein hi ----
        if not name or len(name) < 3:
            raise ValueError("name kam se kam 3 characters ka hona chahiye")
        if not re.fullmatch(r"[a-z0-9-]+", name):
            raise ValueError("name mein sirf small letters, numbers aur - chalein")
        if kind not in ("bucket", "server", "database"):
            raise ValueError(f"kind galat hai, allowed: bucket/server/database")
        if region not in self.allowed_regions:
            raise ValueError(f"region galat hai, allowed: {self.allowed_regions}")

        # ---- instance attributes ----
        self.name = name
        self.kind = kind
        self.region = region
        self.tags = dict(tags or {})      # `or {}` se None bhi handle, copy banti hai
        self.versioning = False
        self._history = []                # private (underscore = andar ka)

        CloudResource._count += 1         # class attribute update (self se nahi!)
        self._log("created")

    # ---- private helper ----
    def _log(self, action):
        self._history.append(action)
        return self

    @property
    def history(self):
        return list(self._history)        # copy dete hain, andar wali list safe

    # ---- chainable methods (return self) ----
    def tag(self, key, value):
        self.tags[key] = value
        self._log(f"tag:{key}")
        return self

    def enable_versioning(self):
        self.versioning = True
        self._log("versioning:on")
        return self

    def rename(self, new_name):
        if not new_name or len(new_name) < 3:
            raise ValueError("naya naam bhi 3+ characters ka ho")
        self._log(f"rename:{self.name}->{new_name}")
        self.name = new_name
        return self

    # ---- read methods ----
    @property
    def arn(self):
        """AWS jaisa resource naam."""
        return f"arn:aws:s3:{self.region}:123456789012:{self.name}"

    def __repr__(self):
        return (f"CloudResource(name={self.name!r}, kind={self.kind!r}, "
                f"region={self.region!r}, tags={len(self.tags)}, versioning={self.versioning})")

    # ---- class method: poore class ka data ----
    @classmethod
    def total_created(cls):
        return cls._count


# ---------------- 1) Basic creation ----------------
print("1) Object banana:")
r1 = CloudResource("khushi-data")
print("  ", r1)
print("   arn:", r1.arn)

# ---------------- 2) Method chaining ----------------
print("\n2) Method chaining (ek line mein 3 kaam):")
r2 = (
    CloudResource("backup-data", kind="bucket", region="us-east-1")
    .tag("owner", "khushiyadav-Dev")
    .tag("project", "100-days")
    .enable_versioning()
)
print("  ", r2)
print("   tags:", r2.tags)
print("   history:", r2.history)

# ---------------- 3) Validation ka asar ----------------
print("\n3) Validation:")
for kwargs in [
    {"name": "ab"},
    {"name": "My Bucket"},
    {"name": "valid-name", "kind": "lambda"},
    {"name": "valid-name", "region": "mars-1"},
]:
    try:
        CloudResource(**kwargs)
    except ValueError as err:
        print(f"   {kwargs} -> {err}")

# ---------------- 4) Class attribute vs instance attribute ----------------
print("\n4) Class vs instance:")
print("   total created:", CloudResource.total_created())
print("   r1.__dict__ keys:", list(r1.__dict__))
print("   class attribute (allowed_regions):", CloudResource.allowed_regions)
print("   instance se padha:", r1.allowed_regions)

# ---------------- 5) Mutable attribute ka khatra ----------------
print("\n5) Mutable default ka khatra:")

class BadConfig:
    tags = {}                     # GALAT: sab objects ek hi dict share karte hain

    def __init__(self, name):
        self.name = name

class GoodConfig:
    def __init__(self, name, tags=None):
        self.name = name
        self.tags = dict(tags or {})   # SAHI: har object ki apni dict

b1, b2 = BadConfig("a"), BadConfig("b")
b1.tags["x"] = 1
print("   BadConfig : b1.tags =", b1.tags, "| b2.tags =", b2.tags, "<- share ho gaya!")

g1, g2 = GoodConfig("a"), GoodConfig("b")
g1.tags["x"] = 1
print("   GoodConfig: g1.tags =", g1.tags, "| g2.tags =", g2.tags, "<- alag hain")

# ---------------- 6) History copy ka fayda ----------------
print("\n6) Encapsulation chhoti si:")
r1.tag("env", "dev")
h = r1.history
h.append("hacker ne kuch joda")
print("   bahar ki list:", h)
print("   asli history :", r1.history, "<- safe, kyunki copy mili")

print("""================ YAAD RAKHO ================
1. __init__ mein validation karo — galat object kabhi na bane
2. Mutable default (tags={}) class attribute mein KABHI na rakho -> sab share karte hain
3. `tags=None` + `dict(tags or {})` = har object ki apni copy
4. Method chaining ke liye `return self` likho
5. _underscore = internal method/attribute (bahar se use mat karo)
6. @property se method ko attribute jaisa padho (r1.arn)
7. Class attribute update: ClassName._count += 1 (self se nahi)
8. @classmethod se poore class ka data (cls.total_created())
============================================
""")
