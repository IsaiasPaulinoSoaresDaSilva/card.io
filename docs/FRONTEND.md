# Frontend flow and navigation

## Product flow

The frontend is organized around the clinical work cycle rather than around technical entities:

```text
Login
  ↓
Visão geral / Painel
  ├─ Casos urgentes → Estação de leitura
  ├─ Exames recentes → Worklist
  └─ Enviar exame → Entrada segura → processamento assíncrono

Worklist → filtros/busca → Estação de leitura
Fila → status do processamento → Estação de leitura
Estação de leitura → viewer DICOM → achados assistidos → rascunho de laudo
```

## Navigation model

The authenticated shell has three primary destinations:

- **Visão geral**: workload summary, urgent cases, recent studies, queue count.
- **Exames**: searchable and filterable worklist. Desktop uses a table; mobile uses study cards.
- **Fila**: processing queue with pending, active, and failed counts plus direct links to studies.
- **Enviar**: protected intake surface for DICOM or ZIP uploads with explicit next steps.

The study detail route is treated as a reading station. It contains a back link to the worklist, patient/study context, status and urgency, series/image counts, the DICOM viewer, per-vessel findings, and the editable report panel.

## UX decisions

- The first action on the dashboard is operational: open the worklist or upload a study.
- Statuses and urgencies are translated to user-facing language. Raw API values are not shown directly.
- The worklist supports search by patient/MRN and filtering by status/urgency without a new backend endpoint.
- Empty, loading and error states explain what the user can do next.
- Every AI result surface keeps an explicit non-diagnostic notice and physician-review signal.
- The shell is responsive: the sidebar becomes a mobile drawer, the worklist becomes cards, and the study layout collapses to one column.
- Keyboard focus is visible and reduced-motion preferences are respected.
- Login no longer ships with prefilled credentials. Demo credentials remain documented in the root README only.

## Component responsibilities

- `apps/web/src/app/(app)/layout.tsx`: authenticated shell, responsive navigation, disclaimer, locale control and hydration guard.
- `apps/web/src/app/(app)/dashboard/page.tsx`: work center and high-priority entry points.
- `apps/web/src/app/(app)/studies/page.tsx`: worklist, client-side search and filters.
- `apps/web/src/app/(app)/studies/[id]/page.tsx`: reading station composition.
- `apps/web/src/components/DicomViewer.tsx`: Cornerstone lifecycle and DICOM stack rendering only.
- `apps/web/src/components/ReportPanel.tsx`: report generation, physician notes and export actions.
- `apps/web/src/components/StatusBadge.tsx`: semantic translation of status and urgency values.
- `apps/web/src/lib/i18n.ts`: pt-BR and English copy. Add new interface copy here instead of inline strings.

## Next frontend improvements

1. Move worklist search and filters to the API for large datasets.
2. Add retry/cancel controls to the processing queue.
3. Add viewer tool state (stack index, window/level, pan/zoom, MPR/CPR) to a study-scoped store.
4. Add report autosave/version history and explicit sign-off state.
5. Add component-level visual regression tests at desktop and mobile breakpoints.
