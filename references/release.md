# Verify a release candidate

Identify the exact candidate using a commit or artifact digest. Include uncommitted changes in the digest if present. Recheck after changes. Inspect CI definitions and use the project's actual commands. Avoid production writes. Collect evidence for these keys.

| Key | Required evidence |
|---|---|
| scope | Every requested journey mapped to a verified result |
| build | Clean install, production build or equivalent, static checks |
| tests | Relevant unit, integration, regression and end-to-end results |
| access | Authentication, role isolation, secret handling, dependency review |
| data | Integrity, migrations, retention, privacy and restore checks |
| ux | Real browser flows, keyboard access, responsive and failure states |
| performance | Representative measurements against stated targets |
| operations | Configuration, staging smoke test, monitoring and alerts |
| rollback | Rehearsed recovery or documented tested reversal |

Add named checks for product-specific risks. Write a temporary JSON report with this shape, expanding checks to include every key.

    {"revision":"candidate-digest","checks":{"build":{"status":"passed","evidence":"Exact command, environment, result and log reference"}}}

Use passed, failed, blocked, unverified or na. Give a concrete rationale for na. Scope, build and tests always require a pass. Run the bundled script using its absolute path.

    python3 /path/to/scripts/forge.py check report.json candidate-digest

A nonzero exit blocks readiness. The helper checks coverage and status only. Inspect evidence independently, confirm it applies to the candidate and reject placeholders, stale results and unjustified exclusions. Missing environments or unavailable credentials leave checks unverified. Report the candidate, verdict, evidence, blockers and fixes. Distinguish staging verification from live deployment.
