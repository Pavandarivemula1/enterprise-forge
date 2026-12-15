# Enterprise Forge 3 · local alpha

Run repeatable checks against a Git working tree. Record failures, rerun the same command after a fix and catch stale results. The companion Codex skill handles planning and implementation. This CLI works without an AI subscription.

## Try it in a minute

Use Python 3.10+ and Git on Linux. From a trusted checkout build a standalone Python archive with the standard library.

```sh
python3 -m zipapp scripts -m cycle:cli -p '/usr/bin/env python3' -o /tmp/enterprise-forge.pyz
python3 /tmp/enterprise-forge.pyz demo
```

The demo uses a disposable Git repository. Expect a failed assertion, a blocked manual override, one successful repair and a blocked stale result. The demo itself exits zero when all these outcomes occur.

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
