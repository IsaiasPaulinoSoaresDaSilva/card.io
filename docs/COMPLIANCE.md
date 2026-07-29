# Compliance & Security Posture

> This prototype is **not** approved medical software and has **not** been
> clinically validated. The bundled AI is a **deterministic hash-based
> placeholder, not a trained model** — see [AI.md](AI.md). This document
> describes the security-aware architecture and the gap to a regulated product.

## Medical disclaimer (enforced in product)

Every AI output path carries: "AI-assisted analysis only · Not intended for
autonomous diagnosis · Requires physician validation." Findings use
non-definitive language ("Possible…", "Findings may suggest…", "Requires
physician confirmation"). Enforced in `app/ai/placeholder.py`,
`app/services/report_builder.py`, and the web `DisclaimerBanner`. Do not
weaken this wording, including after a real model is plugged in (until the
device is clinically validated and regulated).

## Implemented today

- **AuthN/AuthZ**: JWT access/refresh, **bcrypt 4.0.1** password hashing
  (pinned — newer bcrypt breaks the `passlib` backend detection), RBAC with
  4 roles (Admin / Cardiologist / Radiologist / Technician).
- **Audit trail**: append-only `audit_logs` for login, upload, export, edits.
  Recorded with actor, resource, IP, and a JSONB detail blob.
- **Secrets**: environment-only; no hardcoded credentials; `.env` gitignored;
  the seed admin password is overridable via `SEED_ADMIN_PASSWORD`.
- **Least privilege uploads/edits** via role guards on every mutating route.
- **Data separation**: pixel data in object storage (MinIO), metadata in
  Postgres. Browser receives only short-lived presigned URLs (1 h default).
- **CORS**: API restricted to the dev web origin; MinIO presigned GETs
  served with appropriate CORS headers for the viewer.

## Required before production (gap list)

| Area | Required |
|------|----------|
| Encryption at rest | Enable Postgres TDE / volume encryption + MinIO SSE-KMS |
| Encryption in transit | TLS everywhere; mTLS between services |
| PHI minimization | DICOM de-identification on ingest; pseudonymized MRN |
| Consent (LGPD) | Patient consent capture + data-subject request workflow |
| Access reviews | Periodic RBAC review; session revocation list |
| Backup / DR | Encrypted backups, tested restore, retention policy |
| Pen testing | Independent security assessment |
| Logging | Centralized, tamper-evident audit-log shipping |
| Real model validation | Clinical performance + subgroup/bias analysis ([AI.md](AI.md)) |

## LGPD / HIPAA-aware notes

- **LGPD (Brazil)**: health data is "dado sensível" — requires explicit
  consent, documented legal basis, and DPO oversight. The audit log and a
  de-identification pipeline are prerequisites.
- **HIPAA-inspired**: treat all study data as PHI; enforce access controls,
  audit, encryption, and BAA-equivalent contracts with any cloud provider.
- The seed script generates **synthetic** DICOM only — no real PHI ever lives
  in the demo data.

See [ROADMAP.md](ROADMAP.md) for the regulatory (ANVISA/FDA) path.
