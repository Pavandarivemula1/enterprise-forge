# Enterprise Forge V3 documentation and verification plan

**Decision proposed · 15 December 2026 · Baseline [4041be3](https://github.com/Pavandarivemula1/enterprise-forge/tree/4041be31667dc250b4c348d76fc69f05f82c77fa)**

A new developer should be able to run the product from a clean checkout. A user should be able to complete the promised task. An operator should be able to recover a failed release. Each claim needs a reproducible check or an explicit record of what remains unknown. These are proposed V3 requirements. None of the new enforcement below ships in V2.

## 1. Evidence and limits

At the baseline, Git tracked ten files. Four reference guides exist. [Execution guidance](../references/execution.md#L31) requests setup and rollback information. [Project memory](../SKILL.md#L25) is local. Neither gives a new maintainer a committed onboarding path. The [nine release categories](../scripts/forge.py#L8) include no documentation check.

**Experiment D0.** Run `python3 docs/evidence/reproduce-v2.py` from the repository with the V2 scripts and Git available. The [diagnostic](evidence/reproduce-v2.py) creates a temporary repository. It first records a real startup failure, then deliberately substitutes a manual observation and placeholder report. [Captured output](evidence/v2-result.txt) shows startup exited 1, the combined gate exited 0, and unchanged startup still exited 1. The helper warned that manual verification remained necessary. No production system was tested. This demonstrates an override path, not a measured failure rate.

The cause is visible in [cycle.py](../scripts/cycle.py#L111-L127), which lets an observation replace the latest result, and [forge.py](../scripts/forge.py#L25-L38), which accepts any nonempty evidence string. All three [existing tests](../tests/test_cycle.py) passed in the same review. They cover useful mechanics but do not establish that a release claim is true. Keep D0 as a historical diagnostic. In V3 a separate regression test must expect rejection.

## 2. Two audiences for Forge to serve

**Forge itself.** Maintain a short repository README with supported environments, installation, first run in a disposable project, permissions, upgrades, removal and known limitations. Provide a CLI reference covering command syntax, timeouts, exit codes, local state, recovery after interruption and data exclusions. Include a contributor guide with the test command and an example of a rejected release. Keep the runtime skill entrypoint short, linking only the relevant guidance. Ship the matching references with each skill package and test the extracted package separately from the repository.

**Each product Forge builds.** Discover the existing documentation layout first. Maintain a single entry page with routes by reader and version. Keep setup, common tasks, reference and design rationale distinct when the material warrants it, following [Diátaxis](https://diataxis.fr/). A small CLI can fit all four in one README. Never generate empty sections just to satisfy a count.

| Reader and trigger | Deliverable and accountable role | Evidence required |
|---|---|---|
| Product owner, new or changed scope | Product lead records actors, outcomes, exclusions, constraints and stable requirement IDs | Each promised journey links to acceptance examples and actual checks. Unresolved product choices remain visible |
| New contributor, build or dependency change | Maintainer records prerequisites, pinned runtime, install, sample configuration, initialization, startup, test and reset | Fresh checkout reaches an observable result using only the guide and declared prerequisites |
| End user or admin, changed behavior | Feature owner updates first success, normal tasks, role differences, error recovery and accessible alternatives | Walk through the instructions with representative accounts. Check expected final state and one failure |
| Maintainer, costly decision | Technical lead records system boundaries, data flow and an architecture decision with alternatives, trade-offs, date and supersession links | Compare diagram against actual services and interfaces. Trace one request and one failure through the system |
| Integrator, public contract change | API owner updates versioned schema, authentication, payloads, pagination, errors, retries, compatibility and migration examples | Validate schemas and execute representative examples against an isolated service. Verify actual response body and status |
| Data owner, schema or retention change | Data maintainer documents ownership, classification, migration order, backups, restore, deletion and irreversible steps | Rehearse on synthetic data. Check counts and invariants before and after recovery |
| Operator, deployable service | Service owner records environments, config names, rollout, health signals, thresholds, escalation, rollback and recovery objectives | Run a staging drill and record observed recovery time, data loss, health checks and limitations |
| Release consumer, version change | Release owner publishes user impact, breaking changes, upgrade steps, known limitations and support route | Upgrade a supported prior version where applicable. Verify links target the released version |

Assign roles to real maintainers where available. Record an unassigned owner openly. Do not manufacture approvals. For HTTP APIs use the project's supported [OpenAPI specification](https://spec.openapis.org/oas/v3.1.1.html) where appropriate. Use the [ADR project](https://adr.github.io/) as a model for consequential decisions. Neither format proves behavior by itself.

## 3. Lifecycle and drift prevention

1. **Intake.** Inventory the repo, release channels, audience and sensitive material. Identify the canonical source for each fact. Use configuration definitions for defaults, the contract for API shapes and a decision record for rationale. Flag contradictions with observed behavior.
2. **Plan.** Attach documentation tasks to each requirement before coding. Record the reader, intended outcome, page or section, owning role, affected source paths and check ID. Add a specific reason for exclusions. A local utility without deployment can omit a staging runbook.
3. **Implement.** Change the guide alongside the feature. Generate repetitive references from authoritative definitions. Write explanations and troubleshooting from observed behavior. Preserve existing conventions and translations. Flag stale translations visibly.
4. **Review.** Compare changed paths and public behavior against the mapping. A changed command, flag, route, environment key, permission, alert or migration triggers targeted review. Permit a documented no-impact decision after checking the behavior. A changed timestamp proves nothing.
5. **Release.** Build the docs from the same revision as the candidate. Check internal links, anchors, generated diffs, examples and the packaged artifact. Retain version-specific guides and point readers to compatible versions. Keep internal runbooks and raw logs out of public builds.
6. **Operate.** Convert failed onboarding, support issues and incidents into a corrected step and regression test. Review fragile external links separately with bounded retries. Revisit the checklist after incidents and when a service changes, consistent with [Google SRE launch guidance](https://sre.google/sre-book/reliable-product-launches/).

## 4. How the proposed gate should work

Store a reviewed mapping in the repository. Generate results outside the candidate tree. The following is an illustrative mapping, never proof of a passing run.

```yaml
requirement: R1
claim: A new contributor can start the service
reader: contributor
page: README.md#quickstart
owner: service-maintainer
inputs: [README.md, package.json, src/server.ts]
checks: [clean-install, start-and-read-health]
required: true
```

For every check, a trusted runner records the candidate digest, documentation digest, check ID, runner version, environment, timestamps, exit code, expected and observed assertion, and artifact location with checksum. Bind the result to the expected CI identity and run. A checksum alone cannot establish who produced it. Keep failed attempts in history. Only a successful rerun of the same required behavior on the current candidate can resolve a failure. A manual review can complement an automated result. It cannot erase it.

Run reviewed test harnesses in disposable environments without production credentials. Never execute arbitrary commands scraped from prose. For Python examples, [doctest](https://docs.python.org/3/library/doctest.html) illustrates checking examples against expected output. For shell instructions keep reviewed executable examples and displayed commands synchronized. Verify the intended outcome, not merely a zero exit code. Redact logs and synthetic screenshots before sharing. Apply project retention and access policies.

**Verdicts.** Fail on contradicted claims, broken required procedures or tampered evidence. Block on missing, stale, inaccessible or untrusted required evidence. Allow explicit exclusions only for inapplicable surfaces with rationale and review. Report optional issues separately. Keep deployment authorization separate from readiness. No automated result certifies that a reader understood the guide.

## 5. Worked example and acceptance tests

For R1, a clean runner reads the published quickstart, installs pinned dependencies, loads sample configuration, starts the documented process, waits within the declared timeout and requests a known route. Assert the expected response and candidate identity, then stop the process and verify cleanup. Have a new reader repeat the steps without private chat context. Record assistance and revise the first ambiguous step. If no independent reader is available, label usability unverified.

| Injected condition | Expected result |
|---|---|
| D0 startup fails, then a manual TODO is submitted | Failure persists. No green release |
| A valid old log is reused after the guide changes | Block until affected checks rerun |
| A required variable is removed from the example | Clean setup fails and identifies the missing key without exposing values |
| API example returns success with the wrong body | Contract assertion fails |
| A guide links to a removed section | Internal link check fails |
| A runbook claims recovery while restored records are missing | Data invariant fails and recovery remains unverified |
| Runner discovers zero required examples | Block even if the test process exits successfully |
| A local-only CLI has no remote service | Documented exclusion accepted for service rollout only |
| A correct guide and working product pass all applicable checks | Pass with inspectable artifacts. No deployment implied |

## 6. Delivery order and proof of progress

| Stage | Deliverable | Exit condition |
|---|---|---|
| 0 · Baseline | Reproduction, transcript and this plan | Reproduce the false pass on V2. Completed |
| 1 · Evidence integrity | Failure history, validated result format, trusted runner and negative tests | D0, stale artifacts and forged results rejected. Known-good fixture accepted |
| 2 · Forge documents itself | Onboarding, reference, troubleshooting and package test | Fresh installation completes a sample run and explains an intentional failure |
| 3 · Product integration | Impact mapping, templates and CI checks | Exercise a CLI, HTTP service and persisted web app. Demonstrate clean setup and catch deliberately stale instructions |
| 4 · Operational rehearsal | Versioned release docs, migration and rollback drills | A second operator can recover staging using the guide. Document residual gaps |
| 5 · Comparison | Publish raw anonymized results and limitations | Compare the same fixtures and budgets across baseline Codex, V2 and V3 before claiming an advantage |

Measure successful unassisted tasks over attempts, time to first successful run, manual interventions, seeded defects missed, good cases falsely blocked, and actual measured credits per completed task when available. Report sample sizes and repeat runs under matched starting conditions. No performance or savings claim follows from this plan.

Keep routine checks inexpensive by rerunning affected examples and internal links on changes. Run the full applicable clean-install and recovery suite for candidate releases. Reuse evidence only when the relevant inputs, environment and trusted provenance match. If a required drill cannot run, disclose that gap instead of lowering the standard.
