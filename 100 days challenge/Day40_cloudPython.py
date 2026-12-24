"""Day 40 — Environment variables aur config (secrets kabhi code mein nahi)

Cloud ka pehla rule: config aur secrets code se BAHAR rehte hain.
Wahi code laptop par, staging par aur production par chalta hai —
farak sirf environment variables ka hota hai.

Chalao: python Day40_challenge.py
"""

import os
from dataclasses import dataclass
from pathlib import Path

BASE = Path(__file__).parent

# ---------------- 1) os.getenv — default ke saath ----------------
print("1) os.getenv:")
print("   HOME        :", os.getenv("HOME"))
print("   AWS_REGION  :", os.getenv("AWS_REGION", "ap-south-1"), "<- default")
print("   SET_NAHI_H :", os.getenv("YEH_SET_NAHI_HAI"), "<- None (key missing)")

# ---------------- 2) Env variables hamesha STRING hote hain ----------------
# "730" string hai, 730 number nahi. Conversion khud karna padta hai.
def env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        raise ValueError(f"{name} integer hona chahiye, mila: {raw!r}")


def env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


print("\n2) Type conversion:")
print("   env_int('MAX_RETRIES', 3)   =", env_int("MAX_RETRIES", 3))
print("   env_bool('DRY_RUN', False)  =", env_bool("DRY_RUN", False))

# ---------------- 3) .env file padhna (bina kisi package ke) ----------------
def load_dotenv(path: Path) -> dict:
    """Simple .env parser: KEY=VALUE lines. # comment ignore."""
    if not path.exists():
        return {}
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


env_file = BASE / "day40.env"
env_file.write_text(
    "# local config — .env git mein nahi jaata\n"
    "AWS_REGION=us-east-1\n"
    "S3_BUCKET=khushi-data\n"
    "MAX_RETRIES=5\n"
    "DRY_RUN=true\n"
    "API_KEY=super-secret-key-123\n",
    encoding="utf-8",
)

file_values = load_dotenv(env_file)
print("\n3) .env file se:", {k: ("***" if "KEY" in k else v) for k, v in file_values.items()})

# ---------------- 4) Config dataclass — ek jagah saari settings ----------------
@dataclass
class Config:
    aws_region: str
    bucket: str
    max_retries: int
    dry_run: bool
    api_key: str | None

    @classmethod
    def from_env(cls, source: dict | None = None) -> "Config":
        """Env variables (ya dict) se config banao. Missing zaroori value par error."""
        get = (source or os.environ).get

        region = get("AWS_REGION")
        if not region:
            raise ValueError("AWS_REGION set nahi hai (env ya .env mein daalo)")

        return cls(
            aws_region=region,
            bucket=get("S3_BUCKET", "default-bucket"),
            max_retries=int(get("MAX_RETRIES", "3")),
            dry_run=str(get("DRY_RUN", "false")).lower() in ("1", "true", "yes"),
            api_key=get("API_KEY"),
        )

    def masked(self) -> dict:
        """Logging ke liye — secrets hide."""
        data = vars(self).copy()
        if data.get("api_key"):
            data["api_key"] = "***"
        return data


print("\n4) Config object:")
try:
    Config.from_env({})                       # AWS_REGION nahi hai
except ValueError as err:
    print("   Error:", err)

config = Config.from_env(file_values)
print("   config     :", config)
print("   masked     :", config.masked(), "<- log mein ye safe hai")

# ---------------- 5) Secrets kabhi print/log nahi ----------------
print("""
5) Secrets ke rules:
   - code mein API key / password kabhi na likho
   - .env file .gitignore mein daalo, GitHub par kabhi push na ho
   - .env.example push karo (values khaali) — dusron ko pata chale kya chahiye
   - logging mein secrets mask karo (config.masked() jaisa)
   - cloud mein secrets -> AWS Secrets Manager / SSM Parameter Store
""")

# ---------------- 6) .env.example banao ----------------
example = BASE / "day40.env.example"
example.write_text(
    "AWS_REGION=ap-south-1\n"
    "S3_BUCKET=\n"
    "MAX_RETRIES=3\n"
    "DRY_RUN=false\n"
    "API_KEY=\n",
    encoding="utf-8",
)
print("6) .env.example bana diya:", example.name, "(values khaali — ye push kar sakti ho)")

# ---------------- 7) Real use: script chalu hone par config check ----------------
print("""
7) Startup par config validate karo (fail fast):

   try:
       config = Config.from_env()
   except ValueError as err:
       print("Config error:", err)
       sys.exit(1)
   # warna aadhe raste par pata chalta hai ki bucket ka naam missing hai
""")

# cleanup
for p in (env_file, example):
    p.unlink(missing_ok=True)
print("cleanup ho gaya:", sorted(p.name for p in BASE.glob("day40*")) or "koi file nahi")

print("""================ YAAD RAKHO ================
1. Config env se: os.getenv("NAME", default)
2. Env values hamesha STRING hoti hain -> int(), bool() conversion likho
3. .env file local ke liye, .gitignore mein; .env.example push karo
4. Config ek dataclass mein rakho (from_env) — poore code mein env dhoondhna band
5. Zaroori config missing ho to startup par hi error do (fail fast)
6. Secrets: code mein nahi, log mein nahi, GitHub par nahi
7. Cloud production mein: AWS Secrets Manager / SSM Parameter Store
============================================
""")
