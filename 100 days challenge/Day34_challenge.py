"""Day 34 — Mini Project 2 (din 1/2): Log Analyzer ka core

Kaam: log file padho, har line ko tod do (parse), aur usse report banao —
kitne INFO/ERROR, kaun si error sabse zyada, kis minute par errors aaye.

Yahi logic aage cloud-data-automation repo ke log_analyzer.py mein jaayega
(CloudWatch logs ka local version).

Chalao: python Day34_challenge.py
"""

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
LOG_FILE = BASE / "day34_app.log"

# Log line ka format:
# 2026-12-18 09:02:44 ERROR database connection failed
LINE_PATTERN = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) "
    r"(?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<level>[A-Z]+)\s+"
    r"(?P<message>.+)"
)

SEVERITY = {"DEBUG": 10, "INFO": 20, "WARNING": 30, "ERROR": 40, "CRITICAL": 50}


# ---------------- 1) Data model ----------------
@dataclass
class LogEntry:
    date: str
    time: str
    level: str
    message: str

    @property
    def timestamp(self) -> str:
        return f"{self.date} {self.time}"

    @property
    def is_problem(self) -> bool:
        return SEVERITY.get(self.level, 0) >= 40          # ERROR ya CRITICAL

    @property
    def normalized_message(self) -> str:
        """Numbers ko N se replace — similar errors ek saath group karne ke liye."""
        return re.sub(r"\d+", "N", self.message).strip()


@dataclass
class LogReport:
    total_lines: int = 0
    parsed: int = 0
    skipped: int = 0
    levels: dict = field(default_factory=dict)
    error_patterns: list = field(default_factory=list)
    errors_per_minute: dict = field(default_factory=dict)
    first_entry: str | None = None
    last_entry: str | None = None
    error_rate_pct: float = 0.0


# ---------------- 2) Parsing ----------------
def parse_log(lines: list[str]) -> tuple[list[LogEntry], int]:
    """Har line ko LogEntry mein badalta hai. Jo match na ho, skip + count."""
    entries, skipped = [], 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
        match = LINE_PATTERN.match(line)
        if not match:
            skipped += 1
            continue
        entries.append(LogEntry(**match.groupdict()))
    return entries, skipped


# ---------------- 3) Analysis ----------------
def analyze(entries: list[LogEntry], total_lines: int, skipped: int) -> LogReport:
    if not entries:
        return LogReport(total_lines=total_lines, skipped=skipped)

    levels = Counter(e.level for e in entries)

    error_patterns = Counter(
        e.normalized_message for e in entries if e.is_problem
    ).most_common(5)

    errors_per_minute = Counter(
        e.time[:5] for e in entries if e.is_problem        # HH:MM
    )

    problems = sum(1 for e in entries if e.is_problem)

    return LogReport(
        total_lines=total_lines,
        parsed=len(entries),
        skipped=skipped,
        levels=dict(sorted(levels.items(), key=lambda kv: -kv[1])),
        error_patterns=error_patterns,
        errors_per_minute=dict(sorted(errors_per_minute.items())),
        first_entry=entries[0].timestamp,
        last_entry=entries[-1].timestamp,
        error_rate_pct=round(problems / len(entries) * 100, 1),
    )


# ---------------- 4) Filters ----------------
def filter_by_level(entries: list[LogEntry], min_level: str = "ERROR") -> list[LogEntry]:
    threshold = SEVERITY.get(min_level.upper(), 0)
    return [e for e in entries if SEVERITY.get(e.level, 0) >= threshold]


def filter_by_time(entries: list[LogEntry], start: str, end: str) -> list[LogEntry]:
    """start/end format: HH:MM (us din ke andar)."""
    return [e for e in entries if start <= e.time[:5] <= end]


# ---------------- 5) Report printing ----------------
def print_report(report: LogReport, title: str = "LOG ANALYSIS REPORT") -> None:
    print("=" * 54)
    print(title)
    print("=" * 54)
    print(f"lines padhi     : {report.total_lines}")
    print(f"parse hui       : {report.parsed}")
    print(f"skip hui        : {report.skipped}")
    print(f"time range      : {report.first_entry} -> {report.last_entry}")
    print(f"error rate      : {report.error_rate_pct}%")

    print("-" * 54)
    print("level wise:")
    for level, count in report.levels.items():
        print(f"  {level:<9}{count:>4}  {'#' * count}")

    print("-" * 54)
    print("top error patterns:")
    if report.error_patterns:
        for msg, count in report.error_patterns:
            print(f"  {count}x  {msg}")
    else:
        print("  koi error nahi mila — healthy")

    print("-" * 54)
    print("errors per minute:")
    for minute, count in report.errors_per_minute.items():
        print(f"  {minute}  {'*' * count} ({count})")

    print("-" * 54)
    if report.error_rate_pct > 20:
        print("ALERT: error rate zyada hai — investigate karo")
    else:
        print("status: healthy")
    print("=" * 54)


# ---------------- 6) Demo ----------------
if __name__ == "__main__":
    SAMPLE_LOG = """2026-12-18 09:00:01 INFO  app started
2026-12-18 09:00:15 INFO  user khushi logged in
2026-12-18 09:01:02 WARNING slow query took 2300ms
2026-12-18 09:02:44 ERROR database connection failed
2026-12-18 09:02:45 INFO  retrying connection
2026-12-18 09:02:50 INFO  database connected
2026-12-18 09:05:10 ERROR timeout calling payment api
2026-12-18 09:06:00 WARNING memory usage 85%
2026-12-18 09:10:30 ERROR database connection failed
2026-12-18 09:15:20 CRITICAL disk space low
2026-12-18 09:16:00 ERROR database connection failed
2026-12-18 09:20:12 ERROR timeout after 9000ms
2026-12-18 09:21:00 INFO  nightly job started
2026-12-18 09:21:40 ERROR timeout after 12000ms
yeh line format mein nahi hai
2026-12-18 09:22:10 DEBUG cache hit ratio 0.87
"""

    LOG_FILE.write_text(SAMPLE_LOG, encoding="utf-8")
    lines = LOG_FILE.read_text(encoding="utf-8").splitlines()

    entries, skipped = parse_log(lines)
    report = analyze(entries, total_lines=len(lines), skipped=skipped)
    print_report(report)

    print("\n--- Filters ---")
    print("ERROR aur usse upar:", [e.time for e in filter_by_level(entries)])
    print("9:05 se 9:16 ke beech:", [e.time for e in filter_by_time(entries, "09:05", "09:16")])

    print("\n--- Pehla error (poora record) ---")
    first_error = filter_by_level(entries)[0]
    print(" ", first_error)
    print("  timestamp:", first_error.timestamp)
    print("  normalized:", first_error.normalized_message)

    LOG_FILE.unlink(missing_ok=True)
    print("\nCleanup ho gaya:", sorted(p.name for p in BASE.glob("day34*")) or "koi file nahi")

    print("""================ YAAD RAKHO ================
1. Log analysis = parse (regex) -> group (Counter) -> report (f-string)
2. Har line ek dataclass mein: aage filter/sort karna aasan ho jaata hai
3. Jo line match na ho use SKIP + COUNT karo (chup-chaap ignore nahi)
4. Numbers ko N se replace karke similar errors group karo (timeout Nms)
5. SEVERITY dict se level compare karo (ERROR >= WARNING)
6. Filter functions alag rakho — report aur filter ko mila dena galti hai
7. Kal isi ka CLI + tests + README banega (din 2/2)
============================================
""")
