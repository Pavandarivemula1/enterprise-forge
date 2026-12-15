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
        p = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.root,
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
        revision = self.call("status").split()[1]
        gates = "scope build tests access data ux performance operations rollback"
        report = dict(revision=revision, checks={g: dict(status="passed", evidence="fixture")
                                                for g in gates.split()})
        path = self.root / ".forge/report.json"
        path.write_text(json.dumps(report))
        self.call("gate", path)
        source.write_text("def twice(x): return 1")
        self.call("gate", path, ok=False)
        self.call("observe", "R1", "manual fixture")
        self.assertIn("mismatched", self.call("gate", path, ok=False))

    def test_timeout(self):
        self.assertIn("exit 124", self.call("test", "--timeout", "1", "R1",
                      sys.executable, "-c", "import time; time.sleep(8)", ok=False))

    def test_block(self):
        self.call("block", "R1", "missing account")
        self.call("add", "R1", "overwrite", ok=False)
        self.assertIn("blocked", self.call("status"))
        self.assertIn("BLOCKED", self.call("gate", "missing", ok=False))
