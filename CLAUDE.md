# CLAUDE.md — context for future Claude sessions

This file is loaded into every Claude Code session in this repo. Keep it tight.

## What this project is

**card.io** — AI-assisted Coronary CT Angiography (Angiotomografia de Coronárias / CCTA)
analysis prototype. Full-stack: Next.js 15 frontend, FastAPI backend, Celery
worker, PostgreSQL + Redis + MinIO. UI is bilingual (pt-BR default, en).

> ⚠️ **This is NOT clinical software.** It is a prototype / clinical decision-support
> scaffold. Every output requires physician validation. See [docs/AI.md](docs/AI.md).

## The single most important fact about the AI

**There is no trained model.** The active engine is `PlaceholderEngine`
([apps/api/app/ai/placeholder.py](apps/api/app/ai/placeholder.py)):
it hashes the `study_id` (SHA-256) and derives the per-vessel stenosis %, plaque
type, calcium score, CAD-RADS, and confidence from bytes of that hash. **It
does not look at pixels.** Numbers look plausible but are fabricated — never
present them as a real analysis. The wrapping disclaimer language is mandatory.

A real model plugs in by implementing `InferenceEngine`
([apps/api/app/ai/base.py](apps/api/app/ai/base.py)) and registering it in
`registry.py`. Nothing else in the stack changes when that happens (M3 on the
roadmap).

## Repo layout

```
apps/api    FastAPI + SQLAlchemy + Alembic + Celery worker (shared package)
apps/web    Next.js 15 (App Router, TS strict, Tailwind, Turbopack)
infra       Dockerfiles + docker-compose
docs        ARCHITECTURE / API / AI / FRONTEND / COMPLIANCE / ROADMAP
.claude/    launch.json for the Preview tool
```

## How it actually runs locally

The Docker VM on most Macs is 4 GB total, which is not enough to compile the
Cornerstone-heavy frontend (OOMs). The verified working setup is **hybrid**:

```bash
# Backend in Docker
cd infra && docker compose up -d postgres redis minio api worker

# Frontend natively on the host (full Mac RAM, Turbopack hot-reload)
cd apps/web && npm install && npm run dev
```

Open <http://localhost:3000> · login `admin@cardio.local` / `ChangeMe123!`
API docs <http://localhost:8000/docs> · MinIO console <http://localhost:9001>.

The frontend workflow is documented in [docs/FRONTEND.md](docs/FRONTEND.md):
**Visão geral → Exames → Estação de leitura**, with **Enviar** as the intake path.
The login form intentionally has no prefilled credentials; use the documented
demo account when testing locally.

Synthetic seed studies:

```bash
docker compose exec api python -m scripts.seed
```

## Non-obvious gotchas (do NOT re-discover these)

- **`passlib` + `bcrypt` 5.x crash on startup** → `bcrypt` is pinned to `4.0.1`
  in `requirements.txt`. Don't unpin.
- **`EmailStr` rejects `.local` TLD** → `UserOut.email` is `str` on output.
  `UserCreate` still uses `EmailStr` for input validation.
- **Presigned URLs use a separate public endpoint** → `S3_PUBLIC_ENDPOINT_URL`
  (default `http://localhost:9000`). Internal ops use `S3_ENDPOINT_URL`
  (`http://minio:9000`). Mixing them breaks the browser viewer.
- **Cornerstone wadouri loader registration** → the v1.86 UMD bundle does not
  auto-register on the same core instance. `DicomViewer.tsx` explicitly sets
  `external.cornerstone` and calls `imageLoader.registerImageLoader("wadouri", …)`.
  Don't "simplify" that.
- **Auth hydration race** → `useHydrated()` ([store.ts](apps/web/src/lib/store.ts))
  guards the app layout. Without it, refreshing or opening a direct study link
  bounces authed users to `/login`.
- **`Base.metadata.create_all`** runs on API startup
  ([bootstrap.py](apps/api/app/bootstrap.py)) for prototype convenience.
  Alembic is wired (`apps/api/alembic`) and supersedes this for staged envs —
  do not run both blindly.
- **`docker compose build` layer cache occasionally serves stale code.** Use
  `--no-cache` when a source edit doesn't appear to land.
- **Frontend production build can fail with `ENOSPC` on a constrained Docker
  VM.** Run `npm run typecheck && npm run build` natively on the host, or free
  disk/RAM before building the Docker `web` image.
- **`src/types/cornerstone.d.ts` is intentional.** The installed
  `@cornerstonejs/dicom-image-loader` UMD bundle does not ship declarations.

## Working conventions

- **No new files unless necessary.** Edit existing ones.
- **No comments that just restate code.** Comments only for non-obvious *why*.
- **Strict TypeScript, strict Pydantic** — both are configured; respect them.
- **Worker imports the API package** — same source of truth for models and
  services. Don't duplicate.
- **Disclaimers are not decoration.** Any new output surface that shows AI
  results must carry the non-definitive language ("Possible…", "Requires
  physician confirmation").

## Verified state (M1)

End-to-end verified in a real browser: login → upload (synthetic) → worker
processes → study detail with Cornerstone viewer painting pixels → per-vessel
findings → report PDF. The frontend was subsequently revised for responsive
navigation, worklist filters, clearer reading-station hierarchy, translated
statuses, and explicit loading/error states. `npm run typecheck` and
`npm run build` pass on the host. All 5 backend services run under Docker. See
[docs/ROADMAP.md](docs/ROADMAP.md) for what's next.
