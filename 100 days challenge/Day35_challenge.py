"""Day 35 — Mini Project 2 (din 2/2): Log Analyzer complete

Din 1 ka core (parse + analyze + report) + aaj ka kaam:
  - argparse CLI:  python Day35_challenge.py app.log --level ERROR --json
  - 12 unittest tests
  - final polish

Chalao: python Day35_challenge.py
"""

import argparse
import json
import re
import sys
import unittest
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

BASE = Path(__file__).parent

LINE_PATTERN = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) "
    r"(?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<level>[A-Z]+)\s+"
    r"(?P<message>.+)"
)

SEVERITY = {"DEBUG": 10, "INFO": 20, "WARNING": 30, "ERROR": 40, "CRITICAL": 50}


# ======================= CORE (din 1) =======================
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
        return SEVERITY.get(self.level, 0) >= 40

    @property
    def normalized_message(self) -> str:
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

    def to_dict(self) -> dict:
        return {
            "total_lines": self.total_lines,
            "parsed": self.parsed,
            "skipped": self.skipped,
            "levels": self.levels,
            "error_patterns": [{"count": c, "message": m} for c, m in self.error_patterns],
            "errors_per_minute": self.errors_per_minute,
            "first_entry": self.first_entry,
            "last_entry": self.last_entry,
            "error_rate_pct": self.error_rate_pct,
        }


def parse_log(lines: list[str]) -> tuple[list[LogEntry], int]:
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


def analyze(entries: list[LogEntry], total_lines: int, skipped: int) -> LogReport:
    if not entries:
        return LogReport(total_lines=total_lines, skipped=skipped)

    levels = Counter(e.level for e in entries)
    patterns = Counter(e.normalized_message for e in entries if e.is_problem).most_common(5)
    per_minute = Counter(e.time[:5] for e in entries if e.is_problem)
    problems = sum(1 for e in entries if e.is_problem)

    return LogReport(
        total_lines=total_lines,
        parsed=len(entries),
        skipped=skipped,
        levels=dict(sorted(levels.items(), key=lambda kv: -kv[1])),
        error_patterns=patterns,
        errors_per_minute=dict(sorted(per_minute.items())),
        first_entry=entries[0].timestamp,
        last_entry=entries[-1].timestamp,
        error_rate_pct=round(problems / len(entries) * 100, 1),
    )


def filter_by_level(entries: list[LogEntry], min_level: str = "ERROR") -> list[LogEntry]:
    threshold = SEVERITY.get(min_level.upper(), 0)
    return [e for e in entries if SEVERITY.get(e.level, 0) >= threshold]


def filter_by_time(entries: list[LogEntry], start: str, end: str) -> list[LogEntry]:
    return [e for e in entries if start <= e.time[:5] <= end]


def format_report(report: LogReport, title: str = "LOG ANALYSIS REPORT") -> str:
    lines = ["=" * 54, title, "=" * 54]
    lines.append(f"lines padhi  : {report.total_lines}")
    lines.append(f"parse hui    : {report.parsed}")
    lines.append(f"skip hui     : {report.skipped}")
    lines.append(f"time range   : {report.first_entry} -> {report.last_entry}")
    lines.append(f"error rate   : {report.error_rate_pct}%")
    lines.append("-" * 54)
    lines.append("level wise:")
    for level, count in report.levels.items():
        lines.append(f"  {level:<9}{count:>4}  {'#' * count}")
    lines.append("-" * 54)
    lines.append("top error patterns:")
    if report.error_patterns:
        for msg, count in report.error_patterns:
            lines.append(f"  {count}x  {msg}")
    else:
        lines.append("  koi error nahi mila — healthy")
    lines.append("-" * 54)
    lines.append("errors per minute:")
    for minute, count in report.errors_per_minute.items():
        lines.append(f"  {minute}  {'*' * count} ({count})")
    lines.append("-" * 54)
    lines.append("ALERT: error rate zyada hai" if report.error_rate_pct > 20 else "status: healthy")
    lines.append("=" * 54)
    return "\n".join(lines)


# ======================= CLI (aaj ka kaam) =======================
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="log-analyzer",
        description="Log file ka analysis report banao",
    )
    parser.add_argument("file", help="log file ka path")
    parser.add_argument("--level", default=None, choices=list(SEVERITY),
                        help="sirf is level aur usse upar ki lines dikhao")
    parser.add_argument("--from", dest="start", default=None, help="HH:MM se")
    parser.add_argument("--to", dest="end", default=None, help="HH:MM tak")
    parser.add_argument("--json", action="store_true", help="JSON output (script ke liye)")
    parser.add_argument("--min-rate", type=float, default=None,
                        help="error rate isse zyada ho to exit code 1")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path = Path(args.file)

    if not path.exists():
        print(f"Error: file nahi mili -> {path}", file=sys.stderr)
        return 1

    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as err:
        print(f"Error: file padhi nahi ja saki -> {err}", file=sys.stderr)
        return 1

    entries, skipped = parse_log(lines)

    if args.level:
        entries = filter_by_level(entries, args.level)
    if args.start and args.end:
        entries = filter_by_time(entries, args.start, args.end)

    report = analyze(entries, total_lines=len(lines), skipped=skipped)

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(format_report(report, title=f"LOG REPORT — {path.name}"))

    if args.min_rate is not None and report.error_rate_pct > args.min_rate:
        print(f"\nFAIL: error rate {report.error_rate_pct}% > {args.min_rate}%", file=sys.stderr)
        return 1
    return 0


# ======================= TESTS =======================
SAMPLE = """2026-12-19 09:00:01 INFO  app started
2026-12-19 09:02:44 ERROR database connection failed
2026-12-19 09:02:45 INFO  retrying
2026-12-19 09:05:10 ERROR timeout after 9000ms
2026-12-19 09:06:00 WARNING memory usage 85%
2026-12-19 09:10:30 ERROR database connection failed
2026-12-19 09:15:20 CRITICAL disk space low
yeh galat line hai
"""


class TestParse(unittest.TestCase):
    def test_parses_valid_lines(self):
        entries, skipped = parse_log(SAMPLE.splitlines())
        self.assertEqual(len(entries), 7)
        self.assertEqual(skipped, 1)

    def test_entry_fields(self):
        entries, _ = parse_log(["2026-12-19 09:00:01 INFO  app started"])
        e = entries[0]
        self.assertEqual(e.date, "2026-12-19")
        self.assertEqual(e.time, "09:00:01")
        self.assertEqual(e.level, "INFO")
        self.assertEqual(e.message, "app started")

    def test_empty_lines_ignored(self):
        entries, skipped = parse_log(["", "   ", "2026-12-19 09:00:01 INFO x"])
        self.assertEqual((len(entries), skipped), (1, 0))

    def test_is_problem(self):
        entries, _ = parse_log(SAMPLE.splitlines())
        self.assertEqual(sum(e.is_problem for e in entries), 4)   # 3 ERROR + 1 CRITICAL

    def test_normalized_message(self):
        entries, _ = parse_log(["2026-12-19 09:05:10 ERROR timeout after 9000ms"])
        self.assertEqual(entries[0].normalized_message, "timeout after Nms")


class TestAnalyze(unittest.TestCase):
    def setUp(self):
        lines = SAMPLE.splitlines()
        self.entries, self.skipped = parse_log(lines)
        self.report = analyze(self.entries, len(lines), self.skipped)

    def test_counts(self):
        self.assertEqual(self.report.parsed, 7)
        self.assertEqual(self.report.skipped, 1)
        self.assertEqual(self.report.total_lines, 8)

    def test_levels(self):
        self.assertEqual(self.report.levels["ERROR"], 3)
        self.assertEqual(self.report.levels["CRITICAL"], 1)

    def test_error_rate(self):
        self.assertEqual(self.report.error_rate_pct, 57.1)      # 4/7

    def test_grouping_normalized_errors(self):
        self.assertEqual(self.report.error_patterns[0], ("database connection failed", 2))

    def test_errors_per_minute(self):
        self.assertIn("09:02", self.report.errors_per_minute)

    def test_empty_log(self):
        report = analyze([], 0, 0)
        self.assertEqual(report.parsed, 0)
        self.assertEqual(report.error_rate_pct, 0.0)


class TestFilters(unittest.TestCase):
    def setUp(self):
        self.entries, _ = parse_log(SAMPLE.splitlines())

    def test_filter_by_level(self):
        self.assertEqual(len(filter_by_level(self.entries, "ERROR")), 4)

    def test_filter_by_time(self):
        # 09:02:44, 09:02:45, 09:05:10, 09:06:00 — chaar lines is range mein
        rows = filter_by_time(self.entries, "09:02", "09:06")
        self.assertEqual(len(rows), 4)


class TestCli(unittest.TestCase):
    def setUp(self):
        self.path = BASE / "day35_test.log"
        self.path.write_text(SAMPLE, encoding="utf-8")

    def tearDown(self):
        self.path.unlink(missing_ok=True)

    def test_main_success(self):
        self.assertEqual(main([str(self.path)]), 0)

    def test_missing_file(self):
        self.assertEqual(main([str(BASE / "na_hai.log")]), 1)

    def test_level_filter_runs(self):
        self.assertEqual(main([str(self.path), "--level", "ERROR"]), 0)

    def test_json_output(self):
        self.assertEqual(main([str(self.path), "--json"]), 0)

    def test_min_rate_fails_when_high(self):
        self.assertEqual(main([str(self.path), "--min-rate", "10"]), 1)


# ======================= DEMO =======================
if __name__ == "__main__":
    demo = BASE / "day35_demo.log"
    demo.write_text(SAMPLE, encoding="utf-8")

    print("$ python Day35_challenge.py day35_demo.log")
    main([str(demo)])

    print("\n$ python Day35_challenge.py day35_demo.log --level CRITICAL")
    main([str(demo), "--level", "CRITICAL"])

    print("\n$ python Day35_challenge.py day35_demo.log --min-rate 10   (fail case)")
    code = main([str(demo), "--min-rate", "10"])
    print("exit code:", code)

    demo.unlink(missing_ok=True)

    print("\n=== TESTS ===")
    unittest.main(exit=False, verbosity=1)
