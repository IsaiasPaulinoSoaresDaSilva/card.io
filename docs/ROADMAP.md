# Roadmap

## Milestone status

The M1 frontend revision is complete: responsive shell, work-center dashboard,
searchable/filterable worklist, structured DICOM intake, clearer reading station,
translated statuses, explicit empty/error states, and accessibility basics. See
[FRONTEND.md](FRONTEND.md).

- [x] **M1 — Vertical slice (verified in browser)**
  - Auth/RBAC (Admin / Cardiologist / Radiologist / Technician), bcrypt-hashed
    passwords, JWT access + refresh, audit log
  - DICOM ingest (single + ZIP), pydicom metadata extraction, MinIO object
    storage, server-side thumbnails
  - Celery worker pipeline with the swappable `InferenceEngine` and a
    **deterministic placeholder** ([AI.md](AI.md))
  - Cornerstone.js viewer (zoom/pan, AI-overlay toggle), per-vessel findings,
    CAD-RADS + urgency badges, report PDF/JSON with mandatory disclaimer
  - Dashboard (stats, urgent cases), studies list (auto-refresh), drag-drop
    upload, pt-BR/en i18n
  - Docker Compose (postgres, redis, minio, api, worker, web) + GitHub Actions
    CI + synthetic seed script
  - End-to-end verified in a real browser: login → upload → process → viewer
    painting pixels → report PDF

- [ ] **M2 — Imaging depth**: MPR, curved planar reformation (CPR), vessel
  tracking, 3D volume rendering (vtk.js), side-by-side comparison, HU
  measurement & annotation tools (`@cornerstonejs/tools`), editable findings
  UI.

- [ ] **M3 — Real AI interfaces**: ONNX export/runtime, GPU service profile,
  MONAI/nnUNet bundle integration (non-validated baseline), model registry
  with A/B + versioning, Grad-CAM / attention explainability overlays. The
  `InferenceEngine` seam already exists.

- [ ] **M4 — Segmentation editing**: editable masks (LM/LAD/LCX/RCA),
  confidence display, correction capture feeding a training-data export
  pipeline.

- [ ] **M5 — Platform & interop**: PACS / DICOMweb (WADO-RS / STOW-RS),
  HL7/FHIR report mapping, FFR-CT estimation placeholder, voice dictation,
  findings chat assistant.

- [ ] **M6 — Compliance & deploy**: encryption at rest / in transit,
  consent flows, DICOM de-identification on ingest, Kubernetes manifests,
  CI/CD hardening.

## Bugs fixed during M1 verification (recorded so they don't recur)

These are documented in [../CLAUDE.md](../CLAUDE.md). Don't undo them:

- `bcrypt` pinned `4.0.1` (passlib backend detection crashes on `>=4.1`).
- `UserOut.email` is `str` (EmailStr rejects `.local` TLD on output).
- `S3_PUBLIC_ENDPOINT_URL` (default `http://localhost:9000`) is used **only**
  for browser-facing presigned URLs; internal ops use `S3_ENDPOINT_URL`.
- Cornerstone v1.86 UMD bundle does not auto-register the `wadouri` loader on
  the same core instance — `DicomViewer.tsx` wires `external.cornerstone` and
  calls `registerImageLoader("wadouri", …)` explicitly.
- `useHydrated()` gates the app layout so a refresh / direct study link
  doesn't bounce authenticated users to `/login` before Zustand persist
  rehydrates.

## Future AI training pipeline

The schema already supports a human-in-the-loop pipeline:
`findings.physician_edited` and `annotations.source_ai` distinguish AI output
from physician corrections. The export pipeline (M4) turns confirmed
corrections into labeled training data; federated learning is a later option
to train across sites without moving PHI. Reference datasets a real model
would train against are listed in [AI.md](AI.md).

## Regulatory path (ANVISA / FDA-style) — informational

This is **not** legal advice. A device like this is **Software as a Medical
Device (SaMD)**.

### Brazil — ANVISA

1. Classify risk (RDC 657/2022 / IMDRF SaMD framework) — likely Class II/III.
2. Implement a Quality Management System (ISO 13485) + risk management
   (ISO 14971).
3. Software lifecycle per IEC 62304.
4. Clinical evaluation / validation on representative Brazilian data.
5. Registro/Cadastro with ANVISA; appoint a Brazilian Registration Holder.
6. Post-market surveillance.

### US — FDA

1. Determine pathway (likely 510(k) or De Novo for AI/ML CADx).
2. Predetermined Change Control Plan (PCCP) for model updates.
3. Clinical performance study; bias/subgroup analysis.
4. QMS (21 CFR 820 / ISO 13485), cybersecurity per FDA premarket guidance.
5. Labeling: intended use, limitations, "assist not replace".

### Cross-cutting engineering prerequisites

- Locked, versioned models with traceability (already: `ai_predictions.model_*`).
- Reproducible training + dataset provenance.
- Full audit trail (already: `audit_logs`).
- Explainability (M3) and documented performance metrics.
