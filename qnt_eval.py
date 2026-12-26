"""Offline checks for recorded chatbot replies. Python 3.10+."""
import argparse
import json
import sys
import unicodedata
from pathlib import Path


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def check(row):
    if not isinstance(row, dict) or row.keys() - {"id", "reply", "require", "forbid", "max_chars"}:
        raise ValueError("expected an object with supported fields")
    for key in ("id", "reply"):
        if not isinstance(row.get(key), str):
            raise ValueError(f"{key} must be text")
    if not row["id"].strip() or "\n" in row["id"] or "\r" in row["id"]:
        raise ValueError("expected a nonempty single-line id")
    text = normalize(row["reply"])
    failures = [] if text else ["empty"]
    for rule in ("require", "forbid"):
        terms = row.get(rule, [])
        if not isinstance(terms, list):
            raise ValueError(f"{rule} must be a list")
        for index, term in enumerate(terms):
            if not isinstance(term, str) or not normalize(term):
                raise ValueError(f"{rule} needs nonempty strings")
            if (normalize(term) in text) != (rule == "require"):
                failures.append(f"{rule}[{index}]")
    if "max_chars" in row:
        limit = row["max_chars"]
        if type(limit) is not int or limit < 1:
            raise ValueError("max_chars must be a positive integer")
        if len(row["reply"]) > limit:
            failures.append("max_chars")
    return failures


def evaluate(lines):
    results = {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            errors = check(row)
            if row["id"] in results:
                raise ValueError("duplicate id")
            results[row["id"]] = errors
        except ValueError as exc:
            raise ValueError(f"line {number}: {exc}") from exc
    if not results:
        raise ValueError("no cases found")
    return results


def read(path):
    with path.open(encoding="utf-8-sig") as source:
        return evaluate(source)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    parser.add_argument("--baseline", type=Path, help="previous JSONL cases with the same IDs")
    args = parser.parse_args(argv)
    try:
        current = read(args.cases)
        old = read(args.baseline) if args.baseline else None
        if old is not None and current.keys() != old.keys():
            raise ValueError("baseline and current case IDs must match")
    except (ValueError, OSError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    failed = {key: errors for key, errors in current.items() if errors}
    report = {"total": len(current), "passed": len(current) - len(failed), "failed": failed}
    if old is not None:
        report["regressions"] = [key for key in failed if not old[key]]
        report["fixed"] = [key for key in old if old[key] and key not in failed]
    print(json.dumps(report, indent=2))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
