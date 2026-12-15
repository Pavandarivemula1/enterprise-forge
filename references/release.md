# Verify a release candidate

Identify the exact candidate using a commit or artifact digest. Include uncommitted changes in the digest if present. Recheck after changes. Inspect CI definitions and use the project's actual commands. Avoid production writes. Collect evidence for these keys.

| Key | Required evidence |
|---|---|
| scope | Every requested journey mapped to a verified result |
| build | Clean install, production build or equivalent, static checks |
| tests | Relevant unit, integration, regression and end-to-end results |
| docs | Clean setup, instructions, worked examples and applicable recovery guide |
| access | Authentication, role isolation, secret handling, dependency review |
| data | Integrity, migrations, retention, privacy and restore checks |
| ux | Real browser flows, keyboard access, responsive and failure states |
| performance | Representative measurements against stated targets |
| operations | Configuration, staging smoke test, monitoring and alerts |
| rollback | Rehearsed recovery or documented tested reversal |

Register scope, build, tests and docs as separate IDs. For docs, exercise onboarding from a clean checkout, check changed instructions and execute relevant examples. Register IDs for every applicable remaining row and every additional requirement. Use meaningful, reviewed commands with nonzero exits for failed assertions. Inspect what they test, including whether tests actually ran.

Use the installed forge command or substitute python3 -B /absolute/path/to/scripts/cycle.py.

    forge verify
    forge report > .forge/report.json
    forge gate .forge/report.json

The draft binds passes to latest run IDs. Only for inapplicable optional categories, change unverified to na with a specific evidence rationale of at least 20 characters. Review every exclusion. Missing credentials do not justify exclusion. No manual note can substitute for a mandatory run. For manual work retain supporting observations separately. Regenerate after reruns.

A gate failure blocks release. A pass checks local record consistency only. Independently verify actual coverage, provenance, environment and behavior. Without trustworthy evidence keep readiness unverified. Report candidate, observed outcomes, blockers and remedies. Distinguish staging from production.
