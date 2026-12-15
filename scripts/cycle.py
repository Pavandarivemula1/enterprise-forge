"""Track product requirements and candidate-specific checks. Run from project root."""
import argparse
import contextlib
import io
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
import sys
import uuid
from forge import check, GATES

ROOT = Path(".forge")
STATE = ROOT / "cycle.json"


def digest():
    def git(*args):
        return subprocess.check_output(["git", *args])

    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Run at the repository root")
    files = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    result = hashlib.sha256()
    for raw in sorted(set(files.split(b"\0"))):
        if not raw or raw.startswith(b".forge/"):
            continue
        path = Path(os.fsdecode(raw))
        if path.is_symlink():
            data = b"link" + os.readlink(raw)
        elif not path.exists():
            data = b"deleted"
        elif path.is_file():
            content = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1048576), b""):
                    content.update(chunk)
            data = str(path.stat().st_mode).encode() + content.digest()
        else:
            raise ValueError(f"Check nested repository separately: {path}")
        result.update(raw + b"\0" + hashlib.sha256(data).digest())
    return result.hexdigest()


def save(state):
    ROOT.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=ROOT, delete=False) as stream:
        json.dump(state, stream, indent=2)
        stream.write("\n")
    os.replace(stream.name, STATE)


def run(command, timeout):
    if not command or timeout < 1:
        raise ValueError("Provide a check command and positive timeout")
    proc = subprocess.Popen(command, start_new_session=True)
    try:
        return proc.wait(timeout)
    except (subprocess.TimeoutExpired, KeyboardInterrupt):
        if os.name == "posix":
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            proc.kill()
        proc.wait()
        return 124


def demo():
    original = Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            os.chdir(tmp)
            subprocess.run(["git", "init", "-q"], check=True)
            def step(*args, expected=0):
                with contextlib.redirect_stdout(io.StringIO()):
                    result = main(args)
                if result != expected:
                    raise ValueError("Unexpected demo result")
            app = Path("app.py")
            app.write_text("def twice(x): return x\n")
            step("add", "R1", "Twice 4 must be 8")
            cmd = ("test", "R1", sys.executable, "-B", "-c",
                   "from app import twice; import sys; sys.exit(twice(4) != 8)")
            step(*cmd, expected=1)
            print("FAIL     twice(4) returned 4. Expected 8.")
            step("observe", "R1", "Manual note cannot override failure")
            step("verify", expected=1)
            print("BLOCKED  A manual note cannot erase the failed check.")
            app.write_text("def twice(x): return x*2\n")
            step(*cmd)
            step("verify")
            print("PASS     Fixed the function and reran the same check.")
            app.write_text("def twice(x): return 0\n")
            step("verify", expected=1)
            print("RECHECK  Code changed again. Previous pass is stale.")
        finally:
            os.chdir(original)
    return 0


def verified(item, revision):
    runs = item.get("runs", [])
    if not runs or item.get("status") != "passed":
        return False
    last = runs[-1]
    return (last["revision"] == revision == item["revision"] and
            last["exit"] == 0 and last["command"] == item["command"]
            and last["status"] == "passed" and bool(last["id"]))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="forge", description="Enterprise Forge | local requirement checks")
    parser.add_argument("--version", action="version", version="Enterprise Forge 3.0.0-alpha.2")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("demo", help="Exercise failure, repair and stale results in a temporary repo")
    sub.add_parser("verify", help="Require current successful runs for every registered item")
    sub.add_parser("report", help="Print a JSON release report draft")
    sub.add_parser("history", help="Print recorded attempts as JSON")
    for name in ("add", "block", "observe", "test", "status", "gate"):
        part = sub.add_parser(name)
        if name == "status":
            continue
        if name == "gate":
            part.add_argument("report")
            continue
        part.add_argument("key")
        if name == "test":
            part.add_argument("--timeout", type=int, default=300)
            part.add_argument("command", nargs=argparse.REMAINDER)
        else:
            part.add_argument("detail")
    a = parser.parse_args(argv)
    if a.action == "demo":
        return demo()
    if ROOT.is_symlink() or STATE.is_symlink():
        raise ValueError("Refusing linked state")
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    revision = digest()
    if a.action == "report":
        checks = {}
        for name in sorted(set(GATES).union(state)):
            item = state.get(name, {})
            if verified(item, revision):
                checks[name] = dict(status="passed", evidence=item["runs"][-1]["id"])
            else:
                checks[name] = dict(status="unverified", evidence="")
        print(json.dumps(dict(revision=revision, checks=checks), indent=2))
        return 0
    if a.action == "history":
        print(json.dumps(state, indent=2))
        return 0
    if a.action in ("status", "gate", "verify"):
        print("Candidate", revision)
        pending = []
        for key, item in state.items():
            status = item["status"] if item.get("revision") == revision else "recheck"
            if status == "passed" and not verified(item, revision):
                status = "recheck"
            print(key, status, item["criterion"], item.get("detail", ""))
            if status != "passed":
                pending.append(key)
        if a.action != "status":
            if pending or not state:
                print("BLOCKED: missing or incomplete requirements", *pending)
                return 1
            if a.action == "verify":
                print(f"Verified {len(state)} local checks. Release readiness not assessed.")
                return 0
            return check(a.report, revision, state)
        return 0
    key = a.key.strip()
    if not key or not getattr(a, "detail", "test").strip():
        raise ValueError("Nonempty ID and detail required")
    if a.action == "add":
        if key in state:
            raise ValueError("ID already exists")
        state[key] = {"criterion": a.detail, "status": "pending", "revision": revision}
    elif a.action == "test":
        item = state[key]
        command = a.command[1:] if a.command[:1] == ["--"] else a.command
        if not command or a.timeout < 1:
            raise ValueError("Expected a test command and positive timeout")
        if item.get("command", command) != command:
            raise ValueError("Command changed. Restore the original check or register a new ID.")
        item["command"] = command
        attempt = dict(id=uuid.uuid4().hex, command=command, revision=revision,
                       started=time.time(), status="running", exit=None)
        item.setdefault("runs", []).append(attempt)
        item.update(status="running", revision=revision, detail=" ".join(command))
        save(state)
        start = time.monotonic()
        try:
            code = run(command, a.timeout)
        except OSError as error:
            print(error, file=sys.stderr)
            code = 127
        elapsed = round(time.monotonic() - start, 2)
        item.update(status="passed" if code == 0 and digest() == revision else "failed",
                    detail=f"{item['detail']} (exit {code}, {elapsed}s)")
        attempt.update(status=item["status"], exit=code, seconds=elapsed)
        save(state)
        print(key, item["status"], item["detail"], attempt["id"])
        return int(item["status"] != "passed")
    elif a.action == "observe":
        state[key].setdefault("notes", []).append(dict(revision=revision, text=a.detail))
        print("Note saved. Verification status unchanged.")
    else:
        state[key].update(status="blocked", revision=revision, detail=a.detail)
    save(state)
    return 0


def cli():
    try:
        raise SystemExit(main())
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Cycle error: {error}")


if __name__ == "__main__":
    cli()
