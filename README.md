# card.io

### Clinical imaging, with a second set of eyes.

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-teal.svg)](LICENSE)

**card.io** é uma plataforma de apoio à leitura de Angiotomografia de
Coronárias (CCTA). Ela organiza o fluxo de exames, disponibiliza o viewer DICOM
e prepara sugestões estruturadas para revisão profissional.

> A marca card.io representa uma interface de trabalho clara para um domínio
> complexo. O produto ajuda a localizar contexto, não substitui julgamento
> clínico.

> ⚠️ **MEDICAL DISCLAIMER** — **Clinical decision-support prototype.** Not a
> diagnostic replacement, not approved medical software, intended for
> research / prototype / assisted-workflow purposes only. **All output requires
> physician validation.** The bundled AI is a **deterministic placeholder, not a
> trained model** — see [docs/AI.md](docs/AI.md). Never use any output here for an
> actual clinical read.

Full-stack prototype for uploading, viewing, and AI-assisted *pre-diagnostic*
analysis of Coronary CT Angiography. UI and reports are bilingual (pt-BR
default, en).

## Brand system

| Elemento | Direção |
| --- | --- |
| Posicionamento | Uma estação de trabalho para leitura cardiovascular assistida |
| Personalidade | Precisa, calma, transparente e orientada à ação |
| Voz | Linguagem simples, clínica e não promocional; a incerteza é explícita |
| Cor primária | Teal `#2DD4BF`, usado para ação, foco e sinal de sistema saudável |
| Cor secundária | Azul `#38BDF8`, usado para contexto e processamento |
| Sinal de risco | Âmbar/vermelho, reservado para urgência e revisão necessária |
| Interface | Dark-first, densa o suficiente para worklist, com hierarquia e espaço para leitura |

O produto usa três ideias de navegação que também orientam a marca: **Visão
geral**, **Exames** e **Estação de leitura**. A entrada de dados fica separada
em **Enviar**, para deixar claro quando o usuário está importando material e
quando está interpretando um estudo. O fluxo detalhado está em
[docs/FRONTEND.md](docs/FRONTEND.md).

## Architecture

```
Next.js 15 (web) ──HTTP/JWT──▶ FastAPI (api) ──▶ PostgreSQL
  Cornerstone.js viewer            │              Redis (broker/cache)
  TanStack Query / Zustand         │              MinIO (DICOM + artifacts)
  i18n pt-BR / en                  └──▶ Celery worker ──▶ InferenceEngine
                                            │              (placeholder, swappable)
                                       pydicom / Pillow
```

Deep dives:
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/AI.md](docs/AI.md) — the engine, why it's a placeholder, how to swap in a real model
- [docs/FRONTEND.md](docs/FRONTEND.md) — navigation, workflow and frontend responsibilities
- [docs/API.md](docs/API.md)
- [docs/COMPLIANCE.md](docs/COMPLIANCE.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [CLAUDE.md](CLAUDE.md) — gotchas + conventions for future contributors / Claude sessions

## Monorepo layout

```
apps/api    FastAPI backend, AI pipeline, Celery worker (shared package)
apps/web    Next.js 15 frontend
infra       Dockerfiles + docker-compose
docs        Architecture, API, AI, compliance, roadmap
.claude/    launch.json for the Preview tool
```

## Product flow

```text
Login → Visão geral → Exames → Estação de leitura → Laudo editável
                    ↘ Enviar exame → Fila de processamento ↗
```

The processing queue is intentionally visible: users can see whether a study
was received, is queued, is processing, or failed before opening the reading
station.

## Quick start — recommended hybrid setup

The Cornerstone-heavy frontend doesn't fit in the default 4 GB Docker VM during
compilation (OOM). The verified-working setup runs the **backend in Docker** and
the **frontend natively on the host** (uses your full RAM, Turbopack hot-reload).
This is the setup used to verify M1 end-to-end in a browser.

```bash
cp apps/api/.env.example apps/api/.env       # adjust SECRET_KEY for anything real

# Backend (Docker)
cd infra && docker compose up -d postgres redis minio api worker

# Frontend (host) — requires Node 20+
cd apps/web && npm install && npm run dev
```

Open <http://localhost:3000> · login `admin@cardio.local` / `ChangeMe123!`
API + Swagger: <http://localhost:8000/docs> · MinIO console: <http://localhost:9001>

> **Need the frontend in Docker too?** Bump Docker Desktop to ≥ 8 GB and bring
> up the `web` service via compose. The Dockerfile is configured to produce a
> production build (`next build` + `next start`) for low runtime memory.

## Load synthetic demo studies

The seed script generates **synthetic DICOM** (random-noise volumes with valid
headers) — non-clinical, just for demoing the pipeline.

```bash
docker compose exec api python -m scripts.seed
```

Creates demo users (`cardiologist@`, `radiologist@`, `technician@cardio.local`,
password `ChangeMe123!`) and 3 studies. The worker analyzes them automatically
and you'll see CAD-RADS / urgency / findings in the UI within seconds.

## End-to-end flow (verified)

1. Sign in → 2. Upload a DICOM / ZIP → 3. Worker parses + runs placeholder AI →
4. Open the study: Cornerstone viewer + per-vessel findings + CAD-RADS →
5. Generate report, edit physician notes, export PDF.

The frontend navigation follows the same clinical workflow: **Visão geral →
Exames → Estação de leitura**, with **Enviar** as the secure intake path. See
[docs/FRONTEND.md](docs/FRONTEND.md) for the detailed interaction model.

## Swapping in a real AI model

Implement [`InferenceEngine`](apps/api/app/ai/base.py) and register it in
[`registry.py`](apps/api/app/ai/registry.py). Nothing else in the API, worker,
or frontend changes. ONNX / GPU / MONAI integration is M3 — see
[docs/ROADMAP.md](docs/ROADMAP.md). Training paths and reference datasets are
listed in [docs/AI.md](docs/AI.md).

## Security posture

JWT access + refresh, bcrypt (pinned `4.0.1`), RBAC over four roles (Admin /
Cardiologist / Radiologist / Technician), append-only audit log, env-based
secrets. Production-readiness gaps (encryption at rest, de-identification,
consent flows, etc.) are tracked in [docs/COMPLIANCE.md](docs/COMPLIANCE.md).

## Open source

card.io is released under the [Apache License 2.0](LICENSE). Contributions are
welcome, especially around reproducible imaging pipelines, annotation tooling,
accessibility, and validation documentation.

Please do not submit identifiable patient data, clinical reports, proprietary
model weights, or credentials. Synthetic data is preferred for examples and
tests. The medical disclaimer and placeholder-AI disclosure must remain visible
in derivative interfaces.

## Status

**Milestone 1 complete and verified in a real browser.** Login → upload →
async pipeline → Cornerstone viewer painting DICOM pixels → per-vessel findings
→ report PDF, all in pt-BR/en. Roadmap: M2 (imaging depth), M3 (real model
interface), M4 (annotation editing + training-data export), M5 (PACS/FHIR
interop), M6 (compliance & deploy).
