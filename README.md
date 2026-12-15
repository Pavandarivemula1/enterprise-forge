# Enterprise Forge

**Did the tests pass before or after your coding agent’s last edit?**

Forge records which version of your working tree passed each check. If you or your agent change a file afterward, `forge verify` exits with a failure until you rerun the check. It works before you commit, even when Git still points to the same commit.

[Download the CLI](https://github.com/Pavandarivemula1/enterprise-forge/releases/download/v3.0.0-alpha.2/forge.pyz) · [Try the demo](#try-the-demo) · [Check your project](#check-your-project) · [Contribute](CONTRIBUTING.md)

**3.0.0-alpha.2** · Linux · Python 3.10+ · Git · [MIT](LICENSE)

## Try the demo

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

The demo makes a temporary Git repo, runs a failing check, applies a scripted fix, then breaks the code again. It exits successfully only when Forge catches the expected failures. Your project stays untouched.

Already downloaded [`forge.pyz`](https://github.com/Pavandarivemula1/enterprise-forge/releases/tag/v3.0.0-alpha.2)? Run `python3 forge.pyz demo`. The CLI uses the Python standard library and Git. It runs locally without an AI account.

## Why a note can’t turn a check green

An earlier version of Forge accepted **`TODO` as evidence that a crashing app worked**. The app failed to start. The release checker returned success. The same app crashed again.

[Read the original terminal output](docs/evidence/v2-result.txt) · [Inspect the regression test](tests/test_cycle.py)

That bug shaped three rules in the current CLI.

| What happened | What Forge does |
|---|---|
| Someone added “looks good” after a failure | Saves the note and keeps the failure |
| An agent replaced a failing command with an easier one under the same ID | Rejects the replacement |
| A file changed after the last successful run | Marks the result `recheck` the next time Forge inspects the tree |

## Check your project

Try this in the fresh Forge checkout first. The example uses Forge’s own regression suite, so you can see exactly what the check covers.

**1. Put the CLI on your path.** This builds a single executable from the checkout. The install command skips an existing `forge` executable.

```sh
mkdir -p "$HOME/.local/bin"
build_dir=$(mktemp -d)
python3 -m zipapp scripts -m cycle:cli -p '/usr/bin/env python3' -o "$build_dir/forge"
cp -n "$build_dir/forge" "$HOME/.local/bin/forge"
export PATH="$HOME/.local/bin:$PATH"
forge --version
```

**2. Register a requirement once.** Run from the Git repository root.

```sh
forge add tests "The Forge regression suite passes"
forge test tests python3 -B -m unittest discover -s tests -v
forge verify
```

Look for a `passed` result for `tests` and a verification count of one.

**3. Make an edit, then ask again.** Even a README change counts. Run `forge verify` and look for `recheck`. Rerun the same test command to get a current result.

```sh
forge test tests python3 -B -m unittest discover -s tests -v
forge verify
```

In your own repository, substitute your project's test command on the **first** run. Use a version-controlled script if the underlying steps change often. Review changes to that script just as carefully as changes to the code it tests.

## Hand off work to a coding agent

You can pair Forge with the [Codex skill](SKILL.md) or give an agent that can run shell commands this instruction after registering your checks.

> Run `forge status` before editing. After your final edit, rerun the reviewed checks for this task and run `forge verify`. Report the exact commands, failures and anything you couldn't verify. If a check fails, preserve it and fix the cause. Ask before changing what the test asserts.

Forge never automatically replays commands from a repository. Inspect any command before running it.

## Command guide

| Command | When to use it |
|---|---|
| `forge status` | See the current fingerprint and each requirement’s status |
| `forge history` | Inspect attempts, exit codes, timing and notes as JSON |
| `forge observe tests "Reproduced locally"` | Add context without changing the outcome |
| `forge block tests "Missing test database"` | Keep verification blocked until a successful rerun |
| `forge verify` | Require a current pass for every registered ID |
| `forge report > .forge/report.json` | Draft a release checklist from the latest run IDs |
| `forge gate .forge/report.json` | Check the reviewed report against the current tree and local results |

Use `forge verify` in scripts. `forge status` is informational. A failed check or blocked gate exits with code 1. Invalid command syntax exits with code 2.

<details>
<summary><strong>Why did verification fail?</strong></summary>

- **The test exited zero but Forge marked it failed.** The test may have changed the working tree. Check `git status --short` for generated files. Keep disposable output in an appropriate ignored directory.
- **The command changed.** Each ID binds to its first command and arguments. Restore the original invocation. If you add a separate requirement, the existing one still counts.
- **The check timed out.** The default is 300 seconds. Put the option before the ID, as in `forge test --timeout 600 tests python3 -B -m unittest discover -s tests -v`. Rerun interrupted checks.
- **Local checks passed but the release gate blocked.** The [release procedure](references/release.md) requires separate checks named `scope`, `build`, `tests` and `docs`, plus a decision for each remaining category. Regenerate the report after reruns.

</details>

<details>
<summary><strong>What exactly does Forge fingerprint?</strong></summary>

Forge hashes tracked files and nonignored untracked files, including their paths and file modes, except the root `.forge/` directory. It reads symlink destinations as paths and does not follow them. A large repository takes longer to scan. Nested repositories need separate review.

Ignored inputs, installed dependencies, environment variables and external services can change without changing the fingerprint. Rerun affected checks when those inputs change.

</details>

<details>
<summary><strong>Where is my data stored?</strong></summary>

Forge stores local state in `.forge/cycle.json`. Use one writer at a time. Keep `.forge/` out of commits, deployment bundles and public assets. Arguments and notes are stored in plaintext, so keep credentials out of both.

Back up state before upgrading. V2 passes need fresh runs. To uninstall, remove only the CLI files you installed. Project history stays in the project.

</details>

## What a pass means

A pass means a recorded command exited successfully against the current fingerprint. **A useless test can still pass.** Local history is editable, and Forge cannot authenticate who ran a check. For production decisions, inspect the assertions and confirm the results independently in protected CI.

## Help us find the next false pass

Can you make a stale result look current without editing Forge’s state? Or does a harmless change force expensive reruns in your workflow?

[Open an issue](https://github.com/Pavandarivemula1/enterprise-forge/issues/new) with the smallest safe reproduction you can share. Include the command, what you expected and what happened. Please leave out credentials and private project files.

[Contributor guide](CONTRIBUTING.md) · [Documentation roadmap](docs/v3-documentation-plan.md) · [MIT license](LICENSE)
