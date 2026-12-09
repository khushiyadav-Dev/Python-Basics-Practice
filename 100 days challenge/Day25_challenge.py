"""Day 25 — argparse (apna command line tool banana)

Ab tak hum file chalate the: python Day25_challenge.py
Aaj se aisa tool banayenge:  python tool.py add 250 food --note lunch

Yahi tarika cloud scripts mein use hota hai:
    python sync.py --bucket my-data --dry-run
    python etl.py --input sales.csv --out clean.json

Chalao: python Day25_challenge.py
"""

import argparse
import sys

# ---------------- 1) Sabse simple parser ----------------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="greet",
        description="Chhota CLI tool — 100 days challenge ka day 25",
    )
    parser.add_argument("name", help="aapka naam (zaroori)")
    parser.add_argument("-c", "--count", type=int, default=1, help="kitni baar (default 1)")
    parser.add_argument("-l", "--lang", choices=["hi", "en"], default="hi", help="language")
    parser.add_argument("-v", "--verbose", action="store_true", help="detail print karo")
    parser.add_argument("--version", action="version", version="greet 1.0")
    return parser


def greet(name, count, lang):
    template = {"hi": "Namaste {}!", "en": "Hello {}!"}[lang]
    return [template.format(name) for _ in range(count)]


# ---------------- 2) Subcommands (asli tools ka tarika) ----------------
def build_cli() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="notes", description="Notes app (demo)")
    sub = parser.add_subparsers(dest="command", required=True)

    # notes add <text> [--tag x]
    p_add = sub.add_parser("add", help="naya note add karo")
    p_add.add_argument("text", help="note ka text")
    p_add.add_argument("--tag", default="general", choices=["general", "python", "cloud"])

    # notes list [--tag x]
    p_list = sub.add_parser("list", help="notes dikhao")
    p_list.add_argument("--tag", default=None, choices=["general", "python", "cloud"])

    # notes count
    sub.add_parser("count", help="kitne notes hain")

    return parser


NOTES: list[dict] = []


def run_notes(argv: list[str] | None = None) -> int:
    args = build_cli().parse_args(argv)

    if args.command == "add":
        NOTES.append({"text": args.text, "tag": args.tag})
        print(f"added: {args.text}  [tag={args.tag}]  (total {len(NOTES)})")
        return 0

    if args.command == "list":
        rows = [n for n in NOTES if args.tag is None or n["tag"] == args.tag]
        if not rows:
            print("koi note nahi mila")
            return 0
        for i, note in enumerate(rows, start=1):
            print(f"  {i}. {note['text']:<28} [{note['tag']}]")
        return 0

    if args.command == "count":
        print("total notes:", len(NOTES))
        return 0

    return 1


# ---------------- 3) Demo ----------------
if __name__ == "__main__":
    print("=== 1) Simple parser ===")
    demos = [
        ["Khushi"],
        ["Aarav", "-c", "3"],
        ["Khushi", "--lang", "en", "-v"],
    ]
    for argv in demos:
        print(f"\n$ python Day25_challenge.py {' '.join(argv)}")
        args = build_parser().parse_args(argv)
        for line in greet(args.name, args.count, args.lang):
            print("  ", line)
        if args.verbose:
            print(f"   [verbose] count={args.count}, lang={args.lang}")

    print("\n=== 2) Subcommands ===")
    for argv in [
        ["add", "Day 25 padhna", "--tag", "python"],
        ["add", "S3 bucket banao", "--tag", "cloud"],
        ["add", "revision karna"],
        ["count"],
        ["list"],
        ["list", "--tag", "python"],
    ]:
        print(f"\n$ python Day25_challenge.py {' '.join(argv)}")
        run_notes(argv)

    print("\n=== 3) Galat input par argparse khud error deta hai ===")
    for bad in [["add"], ["list", "--tag", "galat"], []]:
        try:
            run_notes(bad)
        except SystemExit as err:
            print(f"  argv={bad} -> SystemExit (code {err.code})")

    print("\n=== 4) Help free mein milti hai ===")
    print("Terminal mein chalao: python Day25_challenge.py -h")
    build_parser().print_help()

    print("""================ YAAD RAKHO ================
1. ArgumentParser se tool banta hai, -h/--help free milti hai
2. Positional argument zaroori hota hai, --flag optional
3. type=int se conversion, choices=[...] se allowed values, default se fallback
4. action="store_true" se True/False flag (--dry-run, --verbose)
5. action="version" se --version
6. Subcommands: sub.add_parser("add") — jaise git commit / git push
7. parse_args(argv) mein list dena testing ke liye best hai
8. Galat argument par argparse khud message deke exit karta hai (SystemExit)
9. main() se exit code return karo: 0 = success, 1 = fail
============================================
""")
