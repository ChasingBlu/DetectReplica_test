# ChasingBlu R&D Digital Laboratory — Compliance Report (Snapshot)

## Scope
- DetectReplica duplicate-prevention tool; stores serial_no + full_name; no national IDs.
- Runtime offline; primary audit via `audit_log` plus optional tamper-evident secure log.

## Standards & Principles
- REPA pillars observed (Rigorous, Ethical, Precise, Accurate).
- Licensing: Proprietary (ChasingBlu R&D Digital Laboratory, all rights reserved).
- Data minimisation: only required identifiers stored; no network exfil.
- ISO alignment: can map controls to ISO/IEC 27001 Annex A (access control, logging, backup); no formal certification claimed.

## Controls Implemented
- Deterministic duplicate detection; audit of load/claim/report events.
- Optional secure logging (encrypted, chained) when env configured.
- OS-level access control expected for DB/report directories; backup guidance provided.

## Gaps / Pending
- Formal penetration test not performed.
- Customer environment hardening and key management are out of scope and required for full sign-off.
- Integrity attestation (hash/sign backups) recommended if policy demands.
