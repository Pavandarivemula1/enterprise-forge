# Contributing to Enterprise Forge

The most helpful first contribution is a small, reproducible case where Forge accepts stale results or rejects a legitimate check.

1. Try the README demo in a fresh checkout. Search existing issues before opening a new one.
2. For ordinary bugs include OS, Python and Git versions, a minimal synthetic project, the commands, and expected versus actual exit codes. Remove credentials, private paths and customer data. Never upload raw .forge state.
3. For sensitive reports use GitHub private vulnerability reporting if enabled. Do not post sensitive material in a public issue.
4. For a code change add a regression test, update affected instructions and run the commands below. Explain the user-visible change and remaining limitations in your pull request.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B scripts/cycle.py demo
```

Keep the CLI usable with Python's standard library and Git. Avoid telemetry and do not automatically replay commands stored in projects.
