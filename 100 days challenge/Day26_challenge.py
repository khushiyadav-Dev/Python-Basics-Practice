"""Day 26 — Modules aur packages (code ko file mein todna)

Ab tak sab kuch ek file mein tha. Bada project ek file mein nahi rehta —
usko chhote modules mein todte hain. Python mein har .py file ek module hai.

Is din ke liye DO file chahiye (dono ek hi folder mein):
    Day26_challenge.py   <- ye file
    day26_helpers.py     <- apna module

Chalao: python Day26_challenge.py
"""

# ---------------- 1) Standard library modules ----------------
# Python ke saath jo modules aate hain, unhe install nahi karna padta.
import math
import random
import statistics
from datetime import date

print("1) Standard library:")
print("   math.pi          :", round(math.pi, 5))
print("   math.sqrt(144)   :", math.sqrt(144))
print("   math.ceil(4.2)   :", math.ceil(4.2), "| floor:", math.floor(4.8))
print("   math.factorial(5):", math.factorial(5))
print("   math.gcd(24, 36) :", math.gcd(24, 36))

random.seed(42)          # same output har baar (testing ke liye)
print("   random.randint(1,6):", random.randint(1, 6))
print("   random.choice       :", random.choice(["apple", "banana", "mango"]))
print("   random.sample       :", random.sample(range(1, 50), 5))
print("   statistics.mean     :", statistics.mean([78, 92, 65]))
print("   statistics.median   :", statistics.median([78, 92, 65]))
print("   date.today()        :", date.today())

# ---------------- 2) Import ke 3 tarike ----------------
print("\n2) Import ke 3 tarike:")
print("   import math              -> math.sqrt(16) =", math.sqrt(16))
from math import sqrt                       # sirf ek function
print("   from math import sqrt    -> sqrt(16) =", sqrt(16))
import statistics as stats                  # alias
print("   import statistics as st  -> stats.mean =", stats.mean([1, 2, 3, 4]))

# ---------------- 3) Apna module import karna ----------------
# day26_helpers.py isi folder mein hai, isliye seedha import chal jaata hai.
import day26_helpers as helpers
from day26_helpers import slugify, is_valid_email

print("\n3) Apna module (day26_helpers):")
print("   module ka file :", helpers.__file__.split("/")[-1])
print("   add(5, 7)      :", helpers.add(5, 7))
print("   circle_area(3) :", helpers.circle_area(3))
print("   average([1,2,3]):", helpers.average([1, 2, 3]))
print("   slugify        :", slugify("  Python Seekhna Aasan Hai!  "))
print("   valid email    :", is_valid_email("khushi@gmail.com"), "|", is_valid_email("khushi@gmail"))

# ---------------- 4) Module ke andar kya hai ----------------
print("\n4) Module ke andar kya hai:")
print("   public naam:", [n for n in dir(helpers) if not n.startswith("_")])
print("   docstring  :", helpers.__doc__.splitlines()[0])

# ---------------- 5) __name__ ka kamaal ----------------
print("\n5) __name__:")
print("   is file ka __name__   :", __name__)
print("   helper ka __name__    :", helpers.__name__)
print("   Matlab: helpers.py import hui to uska __main__ block nahi chala")
print("           (warna 'day26_helpers.py ko seedha chalaya gaya' print hota)")

# ---------------- 6) Ek module ko dobara load karna ----------------
import importlib
importlib.reload(helpers)         # code badalne ke baad reload (notebook/dev mein kaam ka)
print("\n6) reload ke baad add(1, 2):", helpers.add(1, 2))

# ---------------- 7) Package kya hota hai ----------------
print("""
7) Package = folder jisme __init__.py ho aur usme modules hon:

   myproject/
   |-- main.py
   `-- utils/
       |-- __init__.py        <- package banane ke liye zaroori
       |-- files.py
       `-- cloud.py

   Phir import aise hota hai:
       from utils.files import read_csv
       from utils import cloud

   Package ka fayda: 50 modules ek folder mein organized rehte hain.
""")

# ---------------- 8) Kab module banana chahiye ----------------
print("""8) Kab code ko module mein todo:
   - file 300+ lines ki ho jaye
   - same function 2-3 jagah copy ho raha ho
   - alag alag kaam hain (files, cloud, database) — har ek ka apna module
   - tests likhne hain (module ko test karna aasan hota hai)
""")

print("""================ YAAD RAKHO ================
1. Har .py file = ek module. Folder + __init__.py = package.
2. import math | from math import sqrt | import math as m — teeno sahi
3. Apna module: same folder mein rakho, phir `import file_name` (bina .py)
4. Module ka naam Python built-in se na rakho (random.py, json.py galat)
5. if __name__ == "__main__": block sirf direct chalane par chalta hai
6. dir(module) se module ke saare naam, __doc__ se docstring
7. importlib.reload() se code change ke baad dobara load
8. Standard library pehle dekho — kaam ka module pehle se hota hai
============================================
""")
