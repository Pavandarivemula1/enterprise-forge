"""Run against trusted Forge V2 commit 4041be3. Uses a disposable Git repository."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

cycle = Path(__file__).resolve().parents[2] / "scripts/cycle.py"
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    def run(*args):
        p = subprocess.run(args, cwd=root, capture_output=True, text=True)
        output = (p.stdout + p.stderr).strip().replace(tmp, "<fixture>").replace(sys.executable, "python3")
        print(f"exit {p.returncode} {output}".rstrip())
        return p
    def forge(*args):
        return run(sys.executable, str(cycle), *args)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    (root/"app.py").write_text('raise RuntimeError("cannot start")\n')
    forge("add","R1","Application starts")
    first = forge("test","R1",sys.executable,"app.py")
    forge("observe","R1","TODO")
    rev = json.loads((root/".forge/cycle.json").read_text())["R1"]["revision"]
    keys = "scope build tests access data ux performance operations rollback"
    report = dict(revision=rev, checks={k:dict(status="passed", evidence="TODO")
                                      for k in keys.split()})
    (root/".forge/report.json").write_text(json.dumps(report))
    gate = forge("gate",".forge/report.json")
    last = run(sys.executable,"app.py")
    if not (first.returncode and gate.returncode == 0 and last.returncode):
        sys.exit("V2 false pass not reproduced")
    print("Reproduced V2 false pass. This is a diagnostic, not a release test.")
