"""Local knowledge index and release evidence checker. Python 3.9+."""
import argparse
import datetime
import json
from pathlib import Path
from urllib.parse import urlsplit

GATES = "scope build tests docs access data ux performance operations rollback".split()


def required(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty text")
    return value.strip()


def check(path, revision, state=None):
    report = json.loads(Path(path).read_text(encoding="utf8"))
    if not isinstance(report, dict) or report.get("revision") != required(revision):
        raise ValueError("Missing or mismatched revision")
    checks = report.get("checks")
    if not isinstance(checks, dict):
        raise ValueError("Expected checks object")
    if not state:
        raise ValueError("Use cycle.py gate with a current run history")
    blocked = []
    for name in sorted(set(GATES).union(checks)):
        item = checks.get(name)
        if not isinstance(item, dict):
            blocked.append(name)
            continue
        status = item.get("status")
        evidence = item.get("evidence")
        if status == "na" and name in GATES[4:]:
            if isinstance(evidence, str) and len(evidence.strip()) >= 20:
                continue
        if status != "passed" or name not in state or not isinstance(evidence, str):
            blocked.append(name)
        elif evidence != state[name]["runs"][-1]["id"]:
            blocked.append(name)
    if blocked:
        print("BLOCKED", ", ".join(blocked))
        return 1
    print("Evidence checklist complete. Verify evidence manually.")
    return 0


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="mode", required=True)
    release = commands.add_parser("check")
    release.add_argument("report")
    release.add_argument("revision")
    commands.add_parser("find").add_argument("term")
    add = commands.add_parser("remember")
    for field in ("url", "scope", "rule", "evidence"):
        add.add_argument(field, type=required)
    args = parser.parse_args()
    if args.mode == "check":
        raise ValueError("Use cycle.py gate REPORT for verified run IDs")
    folder = Path(".forge")
    cache = folder / "knowledge.jsonl"
    if folder.is_symlink() or cache.is_symlink():
        raise ValueError("Refusing linked cache")
    entries = []
    if cache.exists():
        with cache.open(encoding="utf8") as source:
            entries = [json.loads(line) for line in source if line.strip()]
    if args.mode == "find":
        matches = [json.dumps(row, ensure_ascii=False) for row in entries]
        print("\n".join([x for x in matches if args.term.casefold() in x.casefold()][-5:]))
        return 0
    url = urlsplit(args.url)
    if url.scheme != "https" or not url.hostname or url.username is not None or url.query:
        raise ValueError("Use a public HTTPS URL without credentials or query parameters")
    row = {k: v for k, v in vars(args).items() if k != "mode"}
    if any(all(old.get(k) == v for k, v in row.items()) for old in entries):
        print("Already indexed")
        return 0
    row["date"] = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    folder.mkdir(exist_ok=True)
    with cache.open("a", encoding="utf8") as target:
        target.write(json.dumps(row) + "\n")
    print("Indexed")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, AttributeError) as error:
        raise SystemExit(f"Cannot complete check or cache operation: {error}")
