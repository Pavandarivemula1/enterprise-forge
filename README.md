# Enterprise Forge

**Your coding agent says “done.” Did the tests pass on the code you have now?**

Forge is a local CLI that ties a check to a Git working tree. A manual note cannot turn a failure into a pass. Edit the code after a successful run and Forge asks for a fresh check.

[Try the demo](#try-the-demo) · [See the original bug](docs/evidence/v2-result.txt) · [Contribute](CONTRIBUTING.md) · [MIT](LICENSE)

## Try the demo

Python 3.10+ and Git on Linux. No API key, package install or AI subscription required.

```sh
git clone https://github.com/Pavandarivemula1/enterprise-forge.git
cd enterprise-forge
python3 -B scripts/cycle.py demo
```

```text
FAIL     twice(4) returned 4. Expected 8.
BLOCKED  A manual note cannot erase the failed check.
PASS     Fixed the function and reran the same check.
RECHECK  Code changed again. Previous pass is stale.
```

The demo uses a temporary repository and a scripted repair. It exits zero only if the expected outcomes occur. Forge records commands you run. It cannot judge test quality or prevent someone from editing local state. Use the optional [Codex skill](SKILL.md) for development workflows.

## Build the CLI

From a trusted checkout, build a single-file Python archive.

```sh
python3 -m zipapp scripts -m cycle:cli -p '/usr/bin/env python3' -o /tmp/enterprise-forge.pyz
python3 /tmp/enterprise-forge.pyz demo
```

To install on your PATH, copy the archive to an unused executable path such as ~/.local/bin/forge. To upgrade, back up the previous archive first. To uninstall, remove only the installed executable. Project history stays in .forge/cycle.json. Keep it local and exclude .forge from commits, deployment and public assets.

## Check a project

From the root of a trusted Git project with a README, run the following example. Replace the check with your own acceptance test for actual product work.

```sh
forge add R1 "README exists and contains text"
forge test R1 python3 -c 'from pathlib import Path; import sys; sys.exit(not Path("README.md").read_text().strip())'
forge status
forge verify
forge history
```

- Use one writer at a time. Each ID binds to its first command. Keep commands stable by using versioned test scripts. A changed command is rejected. Correct the script or restore the original command and rerun. Back up state before any reviewed migration. V2 passes require new runs.
- Use `forge test --timeout 60 R1 COMMAND ...` to change the default 300 seconds. Interrupted attempts require another run. Exit 124 in the recorded command can indicate a timeout.
- `forge observe R1 "note"` adds context only. `forge block R1 "reason"` blocks until a successful rerun. `status` and `history` are informational. `verify` requires current passes for all registered IDs. Failed checks and blocked gates exit 1. Argument errors exit 2.
- Run `forge report > .forge/report.json` after registering checks. Review the draft and run `forge gate .forge/report.json`. See [release procedure](references/release.md). Report files outside .forge can change the candidate fingerprint.

## Trust boundary

Only execute commands you have reviewed. Arguments and notes persist in plaintext. Keep credentials out. Files tracked by Git and nonignored working files contribute to the fingerprint except .forge. Untracked ignored inputs, external services and symlink targets need separate checks. Nested repositories require separate review. Large trees cost more to hash.

Local state is editable. Run IDs bind results to recorded commands but cannot authenticate a runner, detect meaningless tests or certify deployment safety. A command that does nothing and exits zero can pass. For release use reviewed assertions and independently protected CI evidence. The [documentation plan](docs/v3-documentation-plan.md) describes further work.

## Contribute

Run `python3 -B -m unittest discover -s tests -v` and the packaged demo. Keep the [V2 diagnostic](docs/evidence/reproduce-v2.py) as historical evidence. It expects a defect that V3 should reject.
