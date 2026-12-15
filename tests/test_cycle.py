import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/cycle.py"


class Cycle(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        self.call("add", "R1", "Return twice the input")

    def call(self, *args, ok=True):
        p = subprocess.run([sys.executable, "-B", SCRIPT, *args], cwd=self.root,
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0 if ok else 1, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def test_resume_and_release(self):
        source = self.root / "app.py"
        source.write_text("def twice(x): return x")
        cmd = ("test", "R1", sys.executable, "-B", "-c",
               "from app import twice; assert twice(4)==8")
        self.call(*cmd, ok=False)
        self.assertIn("failed", self.call("status"))
        source.write_text("def twice(x): return x*2")
        self.assertIn("recheck", self.call("status"))
        self.call(*cmd)
        self.call("verify")
        self.assertEqual(len(json.loads(self.call("history"))["R1"]["runs"]), 2)
        source.write_text("def twice(x): return 1")
        self.call("verify", ok=False)
        self.call("observe", "R1", "manual fixture")
        self.call("verify", ok=False)

    def test_manual_override(self):
        self.call("test", "R1", sys.executable, "-c", "exit(1)", ok=False)
        self.call("observe", "R1", "TODO")
        self.call("test", "R1", sys.executable, "-c", "exit(0)", ok=False)
        self.assertIn("failed", self.call("status"))
        self.assertIn("BLOCKED", self.call("gate", "missing", ok=False))

    def test_evidence(self):
        for key in ("R1", "scope", "build", "tests", "docs"):
            if key != "R1":
                self.call("add", key, "fixture")
            self.call("test", key, sys.executable, "-c", "pass")
        report = json.loads(self.call("report"))
        path = self.root / ".forge/report.json"
        path.write_text(json.dumps(report))
        self.call("gate", path, ok=False)
        for item in report["checks"].values():
            if item["status"] == "unverified":
                item.update(status="na", evidence="Offline arithmetic fixture only")
        path.write_text(json.dumps(report))
        self.call("gate", path)
        self.call("test", "docs", sys.executable, "-c", "pass")
        self.call("gate", path, ok=False)
        report["checks"]["docs"]["evidence"] = "TODO"
        path.write_text(json.dumps(report))
        self.call("gate", path, ok=False)

    def test_timeout(self):
        self.assertIn("exit 124", self.call("test", "--timeout", "1", "R1",
                      sys.executable, "-c", "import time; time.sleep(8)", ok=False))

    def test_block(self):
        self.call("block", "R1", "missing account")
        self.call("add", "R1", "overwrite", ok=False)
        self.assertIn("blocked", self.call("status"))
        self.assertIn("BLOCKED", self.call("gate", "missing", ok=False))
