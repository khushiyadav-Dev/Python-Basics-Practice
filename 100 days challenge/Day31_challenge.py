"""Day 31 — dataclasses aur Enum

Do cheezein:
  1) @dataclass — data rakhne wali class ka boilerplate (__init__, __repr__, __eq__) khud ban jaata hai
  2) Enum — fixed options ka set (status, priority, plan) — typo se bachav

Chalao: python Day31_challenge.py
"""

from dataclasses import dataclass, field, asdict, astuple, replace
from enum import Enum, IntEnum, auto


# ================= PART 1: dataclass =================
@dataclass
class Student:
    name: str                          # type hint zaroori hai
    age: int
    course: str = "Python"             # default value
    marks: list[int] = field(default_factory=list)   # mutable default ka safe tarika

    @property
    def average(self) -> float:
        return round(sum(self.marks) / len(self.marks), 2) if self.marks else 0.0

    def is_pass(self, cutoff: int = 40) -> bool:
        return self.average >= cutoff


s1 = Student("khushiyadav-Dev", 21, marks=[78, 92, 65])
s2 = Student("Aarav", 20)

print("1) dataclass:")
print("   s1:", s1)                     # __repr__ free
print("   s2:", s2)
print("   average:", s1.average, "| pass?", s1.is_pass())
print("   equal?", s1 == Student("khushiyadav-Dev", 21, marks=[78, 92, 65]))   # __eq__ free

# dict / tuple mein badalna
print("\n   asdict:", asdict(s2))
print("   astuple:", astuple(s2))

# copy with changes (naya object)
s3 = replace(s2, course="AWS", marks=[88])
print("   replace:", s3)

# ---- frozen = immutable ----
@dataclass(frozen=True)
class Point:
    x: int
    y: int

p = Point(3, 4)
print("\n   frozen Point:", p)
try:
    p.x = 10
except Exception as err:
    print("   frozen error:", type(err).__name__)

# ---- order = True se compare/sort ----
@dataclass(order=True)
class Version:
    major: int
    minor: int

print("   sorted versions:", sorted([Version(2, 1), Version(1, 9), Version(2, 0)]))

# ---- default values ke saath dataclass ----
@dataclass
class CloudResource:
    name: str
    region: str = "ap-south-1"
    tags: dict = field(default_factory=dict)
    active: bool = True

    def tag(self, key, value):
        self.tags[key] = value
        return self

r1 = CloudResource("khushi-data").tag("owner", "khushiyadav-Dev")
r2 = CloudResource("backup-data", region="us-east-1")
print("\n   r1:", r1)
print("   r2:", r2)
print("   r1 aur r2 ki tags alag hain:", r1.tags is not r2.tags)


# ================= PART 2: Enum =================
class Status(Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


class Priority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


class Plan(Enum):
    FREE = auto()          # 1
    PRO = auto()           # 2
    TEAM = auto()          # 3


print("\n2) Enum:")
print("   Status.RUNNING      :", Status.RUNNING)
print("   .name / .value      :", Status.RUNNING.name, "/", Status.RUNNING.value)
print("   value se lookup     :", Status("done"))
print("   naam se lookup      :", Status["PENDING"])

print("\n   saare members:")
for s in Status:
    print(f"     {s.name:<8} = {s.value}")

try:
    Status("galat")
except ValueError as err:
    print("\n   galat value par error:", err)

print("\n   Priority compare (IntEnum):", Priority.HIGH > Priority.LOW, "| HIGH == 3 ?", Priority.HIGH == 3)
print("   Plan auto values:", [(p.name, p.value) for p in Plan])

# ---- Enum ka asli fayda: fixed options ----
@dataclass
class Job:
    name: str
    status: Status = Status.PENDING
    priority: Priority = Priority.MEDIUM

    def start(self):
        if self.status is not Status.PENDING:
            raise ValueError(f"job {self.status.value} hai, start nahi ho sakta")
        self.status = Status.RUNNING
        return self

    def finish(self, ok=True):
        self.status = Status.DONE if ok else Status.FAILED
        return self


print("\n3) Enum + dataclass saath:")
job = Job("nightly-etl", priority=Priority.HIGH)
print("  ", job)
job.start()
print("   start ke baad:", job.status)
job.finish(ok=False)
print("   finish ke baad:", job.status, "| priority:", job.priority.name)

try:
    job.start()
except ValueError as err:
    print("   Error:", err)

# status ke hisaab se ginti
jobs = [Job("a").finish(), Job("b").finish(ok=False), Job("c")]
counts = {}
for j in jobs:
    counts[j.status.value] = counts.get(j.status.value, 0) + 1
print("\n   status counts:", counts)

print("""================ YAAD RAKHO ================
1. @dataclass se __init__, __repr__, __eq__ free — data rakhne wali class ke liye best
2. Type hints likhna zaroori hai (name: str)
3. Mutable default ke liye field(default_factory=list) — `= []` nahi
4. frozen=True = immutable, order=True = compare/sort kar sakte hain
5. asdict() / astuple() se dict/tuple, replace() se modified copy
6. Enum se fixed options: galat value par ValueError, IDE autocomplete bhi
7. Enum member: .name (naam), .value (value) | Status("done") se lookup
8. IntEnum int jaisa compare hota hai, auto() se automatic values
9. JSON mein bhejna ho to .value use karo
============================================
""")
