"""Day 22 — Logging (print se aage)

print() sirf screen par dikhata hai. Logging deta hai:
  - level (INFO / WARNING / ERROR)
  - timestamp
  - kaunsa file/function
  - file mein save
  - production mein level badal ke detail kam/zyada

Cloud mein jo logs dikhte hain (CloudWatch, Datadog) — wo isi pattern par hote hain.

Chalao: python Day22_challenge.py
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

BASE = Path(__file__).parent
LOG_FILE = BASE / "day22_app.log"
ROTATE_FILE = BASE / "day22_rotate.log"

# ---------------- 1) Basic setup ----------------
# level=DEBUG ka matlab: DEBUG aur usse upar ke saare levels log honge.
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),   # file mein
        logging.StreamHandler(),                           # terminal mein
    ],
    force=True,        # pehle se koi config ho to reset karo
)

logger = logging.getLogger("day22")

# ---------------- 2) Levels (order yaad rakho) ----------------
print("Level numbers:", {
    "DEBUG": logging.DEBUG, "INFO": logging.INFO, "WARNING": logging.WARNING,
    "ERROR": logging.ERROR, "CRITICAL": logging.CRITICAL,
})

logger.debug("Yeh debug hai — sirf development mein kaam ka")
logger.info("Challenge day 22 shuru")
logger.warning("Memory usage 85% — dhyan do")
logger.error("Database connection fail hua")

# ---------------- 3) Exception ke saath log (traceback bhi) ----------------
try:
    result = 10 / 0
except ZeroDivisionError:
    logger.exception("Calculation fail hui")      # error + poora traceback

# ---------------- 4) Function ke andar logging (asli tarika) ----------------
def divide(a, b):
    logger.debug("divide(%s, %s) call hua", a, b)      # %s style: lazy formatting
    if b == 0:
        logger.error("Zero se divide karne ki koshish")
        raise ValueError("zero se divide nahi")
    return round(a / b, 2)


print("\n--- divide() calls ---")
for a, b in [(10, 2), (10, 0)]:
    try:
        print(f"  {a}/{b} =", divide(a, b))
    except ValueError as err:
        print("  Error:", err)

# ---------------- 5) Child logger (module ke hisaab se) ----------------
db_logger = logging.getLogger("day22.db")
db_logger.info("Child logger se message — naam day22.db dikhega")

# ---------------- 6) Level badalne ka asar ----------------
print("\n--- Level WARNING karke dekho ---")
logger.setLevel(logging.WARNING)
logger.debug("Yeh nahi dikhega (DEBUG < WARNING)")
logger.info("Yeh bhi nahi dikhega")
logger.warning("Yeh dikhega")
logger.setLevel(logging.DEBUG)     # wapas

# ---------------- 7) Log file mein kya likha gaya ----------------
print("\n--- Log file ka content (pehli 6 lines) ---")
for line in LOG_FILE.read_text(encoding="utf-8").splitlines()[:6]:
    print("  " + line)

print("\n  total lines in file:", len(LOG_FILE.read_text(encoding="utf-8").splitlines()))

# ---------------- 8) Rotating file (bada log file control) ----------------
# maxBytes se file rotate hoti hai, backupCount se purani copies rakhi jaati hain.
rotate_logger = logging.getLogger("day22.rotate")
rotate_logger.setLevel(logging.INFO)
rotate_logger.propagate = False    # warna root logger se terminal par DUPLICATE print hoga
rotate_handler = RotatingFileHandler(ROTATE_FILE, maxBytes=500, backupCount=2, encoding="utf-8")
rotate_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
rotate_logger.addHandler(rotate_handler)

for i in range(1, 21):
    rotate_logger.info("line number %s — kuch data likha ja raha hai", i)

print("\n8) Rotating log files:", sorted(p.name for p in BASE.glob("day22_rotate*")))
print("   (500 bytes ke baad file .1 .2 mein rotate ho gayi)")

# ---------------- 9) print vs logging ----------------
print("""
9) print vs logging
   print   : debugging ke liye theek, production mein nahi
   logging : level control + timestamp + file + module naam + rotate
""")

# ---------------- 10) Cleanup ----------------
for path in BASE.glob("day22*.log*"):
    path.unlink(missing_ok=True)
print("Cleanup ho gaya:", sorted(p.name for p in BASE.glob("day22*")) or "koi file nahi")

print("""================ YAAD RAKHO ================
1. logging.basicConfig(level=, format=, handlers=[]) — ek baar shuru mein
2. Levels: DEBUG < INFO < WARNING < ERROR < CRITICAL
3. logger = logging.getLogger(__name__) — har file mein apna logger
4. logger.exception() = error + traceback (except block ke andar)
5. logger.info("x=%s", x) — %s style better hai (message tab banti hai jab zaroorat ho)
6. FileHandler (file) + StreamHandler (terminal) dono saath chal sakte hain
7. RotatingFileHandler se log file ka size control rehta hai
8. propagate = False se duplicate logs (terminal + file) se bachao
9. Secrets (password, API key) kabhi log na karo
============================================
""")
