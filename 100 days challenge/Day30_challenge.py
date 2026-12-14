"""Day 30 — Encapsulation (@property) aur dunder methods

Do cheezein aaj:
  1) @property — method ko attribute jaisa padho, par andar validation rahe
  2) Dunder methods (__str__, __eq__, __len__, __add__) — apni class ko
     Python ke built-in types jaisa behave karwao

Chalao: python Day30_challenge.py
"""

# ================= PART 1: @property =================
class Account:
    """Bank account — balance sirf methods se badlega, seedha nahi."""

    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = balance          # protected (underscore = andar ka)
        self.__pin = "1234"              # private (name mangling)

    # ---- getter ----
    @property
    def balance(self):
        return self._balance

    # ---- setter (validation ke saath) ----
    @balance.setter
    def balance(self, value):
        if value < 0:
            raise ValueError("balance negative nahi ho sakta")
        self._balance = value

    # ---- computed property (store nahi hoti, har baar banti hai) ----
    @property
    def is_empty(self):
        return self._balance == 0

    @property
    def tier(self):
        if self._balance >= 100000:
            return "gold"
        return "silver" if self._balance >= 10000 else "basic"

    def check_pin(self, pin):
        return pin == self.__pin


acc = Account("khushiyadav-Dev", 5000)

print("1) @property:")
print("   balance :", acc.balance)         # method jaisa nahi, attribute jaisa
print("   tier    :", acc.tier)
print("   is_empty:", acc.is_empty)

acc.balance = 15000                        # setter chala (validation ke saath)
print("   naya balance:", acc.balance, "| tier:", acc.tier)

try:
    acc.balance = -100
except ValueError as err:
    print("   Error:", err)

# private attribute bahar se nahi milta
try:
    print(acc.__pin)
except AttributeError as err:
    print("   __pin bahar se nahi mila:", str(err)[:45])
print("   pin sahi?", acc.check_pin("1234"))

# read-only property (setter nahi hai)
try:
    acc.tier = "platinum"
except AttributeError:
    print("   tier read-only hai — set nahi ho sakta")


# ================= PART 2: Dunder methods =================
class Money:
    """Paisa — __add__, __eq__, __lt__ ke saath."""

    def __init__(self, amount, currency="INR"):
        self.amount = round(float(amount), 2)
        self.currency = currency

    def __str__(self):
        """print() aur str() ke liye — user friendly."""
        return f"{self.currency} {self.amount:,.2f}"

    def __repr__(self):
        """Debugging ke liye — object banane wala code."""
        return f"Money({self.amount!r}, {self.currency!r})"

    def __add__(self, other):
        if self.currency != other.currency:
            raise ValueError("currency alag hai, add nahi kar sakte")
        return Money(self.amount + other.amount, self.currency)

    def __eq__(self, other):
        return isinstance(other, Money) and (self.amount, self.currency) == (other.amount, other.currency)

    def __lt__(self, other):
        return self.amount < other.amount

    def __len__(self):
        return len(str(int(self.amount)))       # digits ki ginti (mazedaar example)


print("\n2) Dunder methods:")
a, b = Money(1499.5), Money(700)
print("   str(a)  :", str(a))
print("   repr(a) :", repr(a))
print("   a + b   :", a + b)                 # __add__
print("   a == b  :", a == b)                # __eq__
print("   a > b   :", a > b)                 # __lt__ se
print("   len(a)  :", len(a))                # __len__
print("   sorted  :", [str(m) for m in sorted([b, a])])

try:
    a + Money(10, "USD")
except ValueError as err:
    print("   Error:", err)


class Playlist:
    """__len__, __getitem__, __contains__ ke saath — loop bhi chalega."""

    def __init__(self, name, songs):
        self.name = name
        self.songs = list(songs)

    def __len__(self):
        return len(self.songs)

    def __getitem__(self, index):
        return self.songs[index]           # playlist[0] chalega

    def __contains__(self, item):
        return item in self.songs          # "x" in playlist chalega

    def __str__(self):
        return f"Playlist '{self.name}' ({len(self)} songs)"


pl = Playlist("focus", ["lofi 1", "lofi 2", "rain sounds"])
print("\n3) Playlist (loop/len/in sab kaam karte hain):")
print("  ", pl)
print("   len(pl)      :", len(pl))
print("   pl[0]        :", pl[0])
print("   'lofi 2' in pl:", "lofi 2" in pl)
for i, song in enumerate(pl, start=1):
    print(f"   {i}. {song}")

print("""
================ YAAD RAKHO ================
1. public = x | protected = _x (convention) | private = __x (name mangling)
2. @property se method attribute jaisa padha jaata hai (acc.balance)
3. @x.setter se assignment par validation lagti hai
4. Computed property (tier) har baar calculate hoti hai — store nahi hoti
5. Sirf getter ho to property read-only ban jaati hai
6. __str__ = user ke liye (print), __repr__ = developer ke liye (debug)
7. __eq__ (=), __lt__ (<, sorted), __add__ (+), __len__ (len), __getitem__ (obj[i])
8. __eq__ likho to sochke likho — set/dict key mein use karna ho to __hash__ bhi chahiye
9. Python mein asli private nahi hota, sirf convention + name mangling
============================================
""")
