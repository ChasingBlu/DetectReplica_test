# ChasingBlu R&D Digital Laboratory — Compliance / Certification Posture

## Current State
- REPA pillars: Rigorous (deterministic duplicate check, tests), Ethical (data minimization: serial+name only), Precise/Accurate (primary key on serial_no, clear CLI/GUI flows).
- License: Proprietary, all rights reserved (see LICENSE).
- Operation mode: offline; no network needed after installation.
- Data stored: serial_no, full_name, claim events, audit log; no national ID, phone, or address.
- Alignment references: can map controls to ISO/IEC 27001 Annex A (access control, logging, backup) and ISO/IEC 27002 guidance; no formal certification claimed.

## Assumptions
- Input PDFs are official voter rolls provided by the client.
- Operators are authorized and follow least-privilege access to the machine/DB.
- Client environment provides OS hardening, backups, and access control.
- Arabic OCR model (`ara.traineddata`) is legally obtained and stored locally.

## Pending Items
- Formal security audit/penetration test not yet performed.
- Client sign-off on deployment environment (paths, backup policy, access control).
- Optional: DB/report integrity measures (checksums/signatures) if required by policy.
- Optional: formal ISO/IEC 27001 audit and documentation if customer requires certification scope.

## Notes
- The system is transparent by design (<400 LOC core); audit_log records critical events (load, claim_ok, duplicate_claim, report_generated).
- If compliance standards (e.g., ISO/IEC 27001 controls) apply, map controls to access, backup, and audit requirements; current code supports offline, minimal-data operation.
