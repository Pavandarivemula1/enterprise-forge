"""Track product requirements and candidate-specific checks. Run from project root."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
import sys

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


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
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
    a = parser.parse_args()
    if ROOT.is_symlink() or STATE.is_symlink():
        raise ValueError("Refusing linked state")
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    revision = digest()
    if a.action in ("status", "gate"):
        print("Candidate", revision)
        pending = []
        for key, item in state.items():
            status = item["status"] if item.get("revision") == revision else "recheck"
            print(key, status, item["criterion"], item.get("detail", ""))
            if status != "passed":
                pending.append(key)
        if a.action == "gate":
            if pending or not state:
                print("BLOCKED: missing or incomplete requirements", *pending)
                return 1
            helper = Path(__file__).resolve().with_name("forge.py")
            return subprocess.call([sys.executable, "-B", str(helper),
                                    "check", a.report, revision])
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
        item.update(status="running", revision=revision, detail=" ".join(command))
        save(state)
        start = time.monotonic()
        code = run(command, a.timeout)
        elapsed = round(time.monotonic() - start, 2)
        item.update(status="passed" if code == 0 and digest() == revision else "failed",
                    detail=f"{item['detail']} (exit {code}, {elapsed}s)")
        save(state)
        print(key, item["status"], item["detail"])
        return int(item["status"] != "passed")
    else:
        state[key].update(status="blocked" if a.action == "block" else "passed",
                          revision=revision, detail=a.detail)
    save(state)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Cycle error: {error}")
