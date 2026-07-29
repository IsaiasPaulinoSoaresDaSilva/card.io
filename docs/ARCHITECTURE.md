# Architecture

## Overview

card.io is a service-oriented monorepo: a Next.js frontend, a FastAPI backend,
a Celery worker (sharing the backend Python package), and backing stores
(PostgreSQL, Redis, MinIO). All heavy work (DICOM parsing, AI inference) runs
off the request path in the worker.

## Components

| Service   | Tech                  | Responsibility |
|-----------|-----------------------|----------------|
| `web`     | Next.js 15, TS strict, Turbopack | UI, viewer, i18n, auth client |
| `api`     | FastAPI               | Auth/RBAC, upload, study/report APIs, enqueue jobs |
| `worker`  | Celery                | Parse DICOM → run inference → persist findings |
| postgres  | PostgreSQL 16         | Relational store (9 core tables) |
| redis     | Redis 7               | Celery broker/backend + cache |
| minio     | MinIO (S3)            | DICOM objects, thumbnails, rendered PDFs |

## Verified runtime topology (M1)

The verified working setup runs the **backend in Docker** and the **frontend
natively on the host**. The default 4 GB Docker VM cannot compile the
Cornerstone-heavy frontend without OOM-killing the dev server. Running
`next dev` on the host uses full machine RAM. The browser hits
`localhost:3000` (host Next.js) and the bundled client calls
`localhost:8000` (Docker API). See [../README.md](../README.md) for commands
and [../CLAUDE.md](../CLAUDE.md) for the OOM analysis.

## Request → analysis flow

1. `POST /studies/upload` accepts a DICOM file or ZIP.
2. `services/ingest` extracts blobs, parses metadata (`services/dicom`),
   groups into patient → study → series, stores objects in MinIO, writes rows,
   sets study `QUEUED`, and enqueues `process_study`.
3. Worker (`worker/tasks.process_study`): lists instance keys, calls the active
   `InferenceEngine` (`ai/registry`), writes `findings` + `ai_predictions`,
   sets study `ANALYZED` and urgency.
4. Frontend polls the study until analyzed, renders findings + viewer, then
   generates a report on demand.

## DICOM viewer data path

The viewer streams instances directly from MinIO. The API returns
**presigned URLs** signed with a *public* endpoint
(`S3_PUBLIC_ENDPOINT_URL`, default `http://localhost:9000`) — internal API/
worker ops use the *internal* endpoint (`http://minio:9000`). Mixing them
breaks the browser viewer (the browser can't resolve `minio`). MinIO's
default CORS allows the dev origin.

Cornerstone wiring requires manually registering the `wadouri` loader on the
same core instance the `RenderingEngine` uses; see [DicomViewer.tsx](../apps/web/src/components/DicomViewer.tsx)
and [../docs/AI.md](AI.md).

## AI abstraction

`app/ai/base.py` defines `InferenceEngine` (`predict(InferenceInput) ->
InferenceResult`). `placeholder.py` is a deterministic, hash-based,
non-clinical implementation — it does **not** read pixels. `registry.py`
selects the active engine. This is the single seam for dropping in a real
MONAI/nnUNet/ONNX model (M3) — versioned via `model_name` + `model_version`
recorded on every `ai_prediction`. Full discussion in [AI.md](AI.md).

## Data model

`users, patients, studies, dicom_series, findings, ai_predictions,
annotations, reports, audit_logs`. UUID PKs, `created_at/updated_at`
mixins, JSONB for flexible AI/report payloads. See `apps/api/app/models/`.

## Frontend session model

Zustand with `persist` for the auth token. The app layout is guarded by
`useHydrated()` from [`lib/store.ts`](../apps/web/src/lib/store.ts) — without
it, a refresh or a direct study link bounces the user to `/login` before the
persisted token rehydrates.

## Why these choices

- **Worker shares the API package** — one source of truth for models/services,
  no schema drift between enqueue and execute sides.
- **Object storage for pixels, Postgres for metadata** — keeps the DB small
  and lets the viewer stream instances via presigned URLs.
- **Bootstrap `create_all`** for instant prototype runnability; Alembic is
  wired (`apps/api/alembic`) for staged/production migrations. Don't run both
  blindly against the same DB.
- **Strict AI interface** so clinical-model integration never touches API/UI.
- **Frontend on host, backend in Docker** — pragmatic answer to the 4 GB
  Docker VM constraint without forcing users to restart Docker (which would
  kill other containers on the same host).
