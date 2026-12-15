# Engineering decisions by affected surface

## Product and architecture
Write one acceptance example per role and outcome, including a failure. Trace each example to an implementation and a check. Separate launch requirements from optional ideas. Prefer the existing architecture. Introduce a service or queue only for a demonstrated isolation, scaling or reliability need. Document ownership of writes and recovery after partial failures.

## Interface
Reuse tokens and components. Verify keyboard focus, meaningful labels, screen reader announcements, contrast, reduced motion, narrow and wide layouts, long content and slow networks. Exercise empty, loading, denied, failed, retry and success states in a browser. Reload to verify persistence. Check page metadata and indexability for public pages and exclude private content from public rendering.

## API and storage
Validate inputs at the boundary. Derive identity and tenant from trusted session context. Test owner, wrong tenant, anonymous and revoked access. Enforce uniqueness and invariants in storage. Test concurrent writes, pagination boundaries and retry behavior. For schema changes rehearse expansion, backfill, verification and cleanup on disposable data. Verify old and new clients during rollout.

## Payments, integrations and jobs
Use sandbox accounts. Verify signatures and replay handling, idempotency, timeouts, bounded backoff and reconciliation after missed or out-of-order events. Confirm duplicate requests cannot double charge or double grant. Exercise provider failure and recovery. Keep credentials server-side.

## Operations and data
Minimize collected fields. Verify retention and deletion paths, redact logs, and restrict access by role. Confirm telemetry records useful failures without exposing payloads. Define latency and cost budgets from actual goals. Measure representative workloads in authorized test environments. Check alerts, recovery and restore evidence. Flag jurisdiction-specific obligations for qualified review.

## AI features
Separate retrieved content from instructions. Enforce permissions outside model output. Test representative examples, bad inputs, unavailable providers, latency, cost ceilings and fallback behavior. Record model and evaluation versions.
