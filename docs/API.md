# API Reference

Base URL: `http://localhost:8000`, prefix `/api/v1`. Interactive docs at
`/docs` (Swagger) and `/redoc`. Auth is JWT Bearer except where noted.

CORS is configured for `http://localhost:3000` (the dev web origin).

## Meta
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/health` | no | Liveness |
| GET | `/disclaimer` | no | Medical disclaimer strings |

## Auth
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/login` | no | OAuth2 password form → access + refresh tokens |
| POST | `/auth/refresh` | no | Exchange refresh token |
| GET | `/auth/me` | yes | Current user (returns `email` as plain string — input creation still validates with `EmailStr`) |
| POST | `/auth/users` | Admin | Create a user |

## Studies
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/studies/upload` | Admin/Tech/Radiologist | Upload DICOM or ZIP (multipart `file`) |
| GET | `/studies` | any | List studies (optional `?status=`) |
| GET | `/studies/{id}` | any | Study detail (series, findings, predictions) |
| POST | `/studies/{id}/reprocess` | Admin/Cardio/Radiologist | Re-run pipeline |
| PATCH | `/studies/findings/{id}` | Admin/Cardio/Radiologist | Edit a finding (marks `physician_edited`) |
| GET | `/studies/series/{id}/instances` | any | **Presigned instance URLs for the viewer** (signed with `S3_PUBLIC_ENDPOINT_URL`) |

## Reports
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/reports/generate` | Admin/Cardio/Radiologist | Build a draft report from findings |
| GET | `/reports/{id}` | any | Fetch report |
| PATCH | `/reports/{id}` | Admin/Cardio/Radiologist | Update notes/summary/status |
| GET | `/reports/{id}/pdf` | any | Render + download PDF (also stored in MinIO) |

## Dashboard
| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/dashboard/stats` | any | Counts by status, totals, urgent count |
| GET | `/dashboard/urgent` | any | Urgent studies |

## Auth example

```bash
TOKEN=$(curl -s -X POST localhost:8000/api/v1/auth/login \
  -d 'username=admin@cardio.local&password=ChangeMe123!' | jq -r .access_token)

curl -s localhost:8000/api/v1/studies -H "Authorization: Bearer $TOKEN"
```

## Notes for callers

- **All AI-derived fields are placeholder output.** See [AI.md](AI.md). The
  schema is real; the values are not. Do not surface them as a clinical read.
- The viewer's presigned URLs use a **separate public endpoint** so the browser
  can reach MinIO at `localhost:9000`. Internal operations use the Docker
  hostname `minio:9000`. Configured via `S3_ENDPOINT_URL` and
  `S3_PUBLIC_ENDPOINT_URL`.
- Roles: `admin`, `cardiologist`, `radiologist`, `technician`. The role guards
  shown above are enforced server-side.

## Future: GraphQL

A GraphQL gateway (Strawberry) can sit alongside REST for the read-heavy
viewer queries; the service layer (`app/services`) is already
framework-agnostic.
