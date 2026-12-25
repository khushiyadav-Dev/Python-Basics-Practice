"""Day 41 — Cloud SDK pattern: S3 jaisa Storage class (bina AWS account ke)

Cloud ka SDK (boto3) aise kaam karta hai:
    s3 = boto3.client("s3", region_name="ap-south-1")
    s3.upload_file("local.txt", "my-bucket", "folder/local.txt")

Aaj hum wahi pattern khud banayenge — ek Storage class jo:
  - local folder ko "bucket" maan kar chalti hai (bina AWS keys ke)
  - credentials milne par wahi code asli S3 par chal sakta hai
  - retry, dry-run aur logging ke saath

Chalao: python Day41_challenge.py
"""

import logging
import shutil
import time
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("storage")

BASE = Path(__file__).parent
LOCAL_ROOT = BASE / "day41_local_s3"          # local "cloud"


# ---------------- 1) Retry helper (network calls ke liye) ----------------
def with_retry(func, attempts: int = 3, base_delay: float = 0.05):
    """Fail hone par badhti delay ke saath dobara try karta hai."""
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            return func()
        except Exception as err:               # noqa: BLE001 - transient errors
            last_error = err
            if attempt == attempts:
                break
            delay = base_delay * (2 ** (attempt - 1))     # 0.05 -> 0.1 -> 0.2
            logger.warning("attempt %s fail (%s), %ss baad retry", attempt, err, delay)
            time.sleep(delay)
    raise RuntimeError(f"{attempts} attempts ke baad fail: {last_error}")


# ---------------- 2) Storage class ----------------
class Storage:
    """S3 jaisa interface. use_local=True ho to disk par, warna boto3 se asli S3."""

    def __init__(self, bucket: str, use_local: bool = True, dry_run: bool = False):
        self.bucket = bucket
        self.use_local = use_local
        self.dry_run = dry_run
        self._client = None                    # boto3 client lazy banta hai

    # ---- internal ----
    @property
    def client(self):
        if self._client is None:
            import boto3                       # sirf zaroorat par import
            self._client = boto3.client("s3", region_name="ap-south-1")
        return self._client

    @property
    def _bucket_dir(self) -> Path:
        return LOCAL_ROOT / self.bucket

    def _local_path(self, key: str) -> Path:
        path = self._bucket_dir / key
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    # ---- public API ----
    def upload(self, local_file: Path, key: str | None = None) -> str:
        local_file = Path(local_file)
        if not local_file.exists():
            raise FileNotFoundError(f"file nahi mili: {local_file}")
        key = key or local_file.name

        if self.dry_run:
            logger.info("[dry-run] upload %s -> s3://%s/%s", local_file.name, self.bucket, key)
            return key

        if self.use_local:
            shutil.copy(local_file, self._local_path(key))
        else:
            with_retry(lambda: self.client.upload_file(str(local_file), self.bucket, key))
        logger.info("uploaded %s -> s3://%s/%s", local_file.name, self.bucket, key)
        return key

    def download(self, key: str, dest: Path) -> Path:
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if self.use_local:
            src = self._local_path(key)
            if not src.exists():
                raise FileNotFoundError(f"key nahi mili: {key}")
            shutil.copy(src, dest)
        else:
            with_retry(lambda: self.client.download_file(self.bucket, key, str(dest)))
        return dest

    def list_keys(self, prefix: str = "") -> list[str]:
        if self.use_local:
            if not self._bucket_dir.exists():
                return []
            keys = [
                str(p.relative_to(self._bucket_dir)) for p in self._bucket_dir.rglob("*")
                if p.is_file()
            ]
            return sorted(k for k in keys if k.startswith(prefix))
        resp = self.client.list_objects_v2(Bucket=self.bucket, Prefix=prefix)
        return [obj["Key"] for obj in resp.get("Contents", [])]

    def delete(self, key: str) -> bool:
        if self.dry_run:
            logger.info("[dry-run] delete s3://%s/%s", self.bucket, key)
            return False
        if self.use_local:
            path = self._local_path(key)
            if path.exists():
                path.unlink()
                return True
            return False
        with_retry(lambda: self.client.delete_object(Bucket=self.bucket, Key=key))
        return True

    def size_bytes(self, prefix: str = "") -> int:
        """Bucket ke objects ka total size (local mode mein)."""
        total = 0
        for key in self.list_keys(prefix):
            total += (self._bucket_dir / key).stat().st_size
        return total


# ---------------- 3) Demo ----------------
if __name__ == "__main__":
    # do chhoti files banao jise upload karenge
    f1 = BASE / "day41_sales.csv"
    f2 = BASE / "day41_notes.txt"
    f1.write_text("order_id,amount\nA1,250\nA2,120\n", encoding="utf-8")
    f2.write_text("day 41 notes\n", encoding="utf-8")

    store = Storage("khushi-data", use_local=True)
    print("=== 1) Upload ===")
    store.upload(f1, "sales/2026-12-25.csv")
    store.upload(f2, "docs/notes.txt")
    store.upload(f1, "sales/backup.csv")

    print("\n=== 2) List ===")
    for key in store.list_keys():
        print("  ", key)
    print("  sales/ prefix:", store.list_keys("sales/"))

    print("\n=== 3) Download ===")
    dest = BASE / "day41_downloaded.csv"
    store.download("sales/2026-12-25.csv", dest)
    print("  downloaded:", dest.name, "| content:")
    print("  ", dest.read_text(encoding="utf-8").replace("\n", " | "))

    print("\n=== 4) Size ===")
    print("  total bytes:", store.size_bytes())

    print("\n=== 5) Dry-run (kuch nahi badlega) ===")
    dry = Storage("khushi-data", use_local=True, dry_run=True)
    dry.delete("sales/backup.csv")
    print("  abhi bhi hai?", "sales/backup.csv" in store.list_keys())

    print("\n=== 6) Delete ===")
    print("  deleted:", store.delete("sales/backup.csv"))
    print("  ab keys:", store.list_keys())

    print("\n=== 7) Error cases ===")
    try:
        store.upload(BASE / "na_hai.txt")
    except FileNotFoundError as err:
        print("  ", err)
    try:
        store.download("na_hai.csv", BASE / "x.csv")
    except FileNotFoundError as err:
        print("  ", err)

    print("""
=== 8) Asli S3 par yahi code ===
   store = Storage("my-real-bucket", use_local=False)
   # AWS_ACCESS_KEY_ID + AWS_SECRET_ACCESS_KEY env mein ho (day 40 wala tarika)
   # wahi upload/list/delete chalega — kyunki API same hai
""")

    # cleanup
    shutil.rmtree(LOCAL_ROOT, ignore_errors=True)
    for p in (f1, f2, dest):
        p.unlink(missing_ok=True)
    print("cleanup ho gaya:", sorted(p.name for p in BASE.glob("day41*")) or "koi file nahi")

    print("""================ YAAD RAKHO ================
1. SDK ka pattern: client banao -> method call karo (upload/list/delete)
2. class mein bucket + config rakho, client lazy banao (zaroorat par)
3. Local fallback (use_local) se bina cloud ke development + tests chalte hain
4. Same API dono mode mein — code badalna nahi padta, sirf ek flag
5. Retry + backoff network calls ke liye zaroori
6. dry_run flag destructive kaam se pehle — pehle batao, phir karo
7. Har upload/delete log karo (kaun sa key, kaun sa bucket)
8. Real S3 ka key path hota hai: "sales/2026-12-25.csv" (folders virtual hain)
============================================
""")
