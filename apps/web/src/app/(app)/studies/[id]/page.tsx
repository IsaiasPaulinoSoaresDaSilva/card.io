"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, CalendarDays, Database, RefreshCw } from "lucide-react";
import Link from "next/link";
import { use } from "react";
import { DicomViewer } from "@/components/DicomViewer";
import { ReportPanel } from "@/components/ReportPanel";
import { StatusBadge, UrgencyBadge } from "@/components/StatusBadge";
import { api } from "@/lib/api";
import { useT } from "@/lib/useT";

export default function StudyDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const t = useT();
  const qc = useQueryClient();

  const { data: study, isLoading, isError, refetch } = useQuery({
    queryKey: ["study", id],
    queryFn: () => api.getStudy(id),
    refetchInterval: (q) =>
      ["queued", "processing"].includes(q.state.data?.status ?? "") ? 3000 : false,
  });

  const reprocess = useMutation({
    mutationFn: () => api.reprocess(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["study", id] }),
  });

  if (isLoading) {
    return <div className="space-y-4"><div className="h-4 w-24 animate-pulse rounded bg-surface-2" /><div className="h-10 w-72 animate-pulse rounded bg-surface-2" /><div className="h-80 animate-pulse rounded-2xl bg-surface-2" /></div>;
  }
  if (isError || !study) {
    return <div className="card max-w-xl"><p className="text-sm text-danger">{t("common.error")}</p><button className="btn-ghost mt-4" onClick={() => refetch()}>{t("common.retry")}</button></div>;
  }

  const prediction = study.predictions.at(-1);

  return (
    <div className="space-y-6">
      <Link href="/studies" className="inline-flex items-center gap-2 text-xs text-muted hover:text-accent"><ArrowLeft className="h-3.5 w-3.5" />{t("nav.backToStudies")}</Link>
      <div className="flex flex-col gap-5 border-b border-border pb-6 lg:flex-row lg:items-start lg:justify-between">
        <div>
          <p className="eyebrow">{t("study.eyebrow")}</p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight">{study.patient.full_name}</h1>
          <p className="mt-2 text-sm text-muted">{study.patient.mrn} · {study.description ?? "CCTA"}</p>
          <div className="mt-4 flex flex-wrap items-center gap-2">
            <StatusBadge status={study.status} />
            <UrgencyBadge urgency={study.urgency} />
            {prediction?.cad_rads && (
              <span className="badge bg-accent-2/20 text-accent-2">
                {t("studies.cadrads")} {prediction.cad_rads}
              </span>
            )}
          </div>
        </div>
        <button
          className="btn-ghost self-start text-xs"
          onClick={() => reprocess.mutate()}
          disabled={reprocess.isPending}
        >
          <RefreshCw className="h-4 w-4" />
          {t("study.reprocess")}
        </button>
      </div>

      <div className="grid gap-3 sm:grid-cols-3">
        <div className="card flex items-center gap-3 p-4"><CalendarDays className="h-4 w-4 text-accent" /><div><p className="section-label">{t("study.statusLine")}</p><p className="mt-1 text-sm">{new Date(study.created_at).toLocaleString()}</p></div></div>
        <div className="card flex items-center gap-3 p-4"><Database className="h-4 w-4 text-accent-2" /><div><p className="section-label">{t("study.series")}</p><p className="mt-1 text-sm">{study.series.length} · {study.series[0]?.instance_count ?? 0} {t("study.instances").toLowerCase()}</p></div></div>
        <div className="card flex items-center gap-3 border-warn/30 bg-warn/5 p-4"><RefreshCw className="h-4 w-4 text-warn" /><div><p className="section-label">{t("study.reviewRequired")}</p><p className="mt-1 text-sm">{t("study.aiNotice")}</p></div></div>
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-[1.05fr_0.95fr]">
        <div className="card">
          {study.series[0] ? (
            <DicomViewer seriesId={study.series[0].id} />
          ) : (
            <p className="text-sm text-muted">{t("study.noSeries")}</p>
          )}
        </div>

        <div className="space-y-6">
          <div className="card overflow-hidden">
            <div className="mb-4 flex items-start justify-between gap-3"><div><p className="section-label">{t("study.aiNotice")}</p><h3 className="mt-1 text-lg font-medium">{t("study.findings")}</h3></div><span className="badge bg-warn/15 text-warn">{t("study.reviewRequired")}</span></div>
            <div className="overflow-x-auto"><table className="w-full min-w-[620px] text-sm">
              <thead className="text-left text-muted">
                <tr>
                  <th className="py-2">{t("study.vessel")}</th>
                  <th className="py-2">{t("study.stenosis")}</th>
                  <th className="py-2">{t("study.plaque")}</th>
                  <th className="py-2">{t("study.calcium")}</th>
                  <th className="py-2">{t("study.confidence")}</th>
                </tr>
              </thead>
              <tbody>
                {study.findings.map((f) => (
                  <tr key={f.id} className="table-row">
                    <td className="py-2 font-medium uppercase">{f.vessel}</td>
                    <td className="py-2">{f.stenosis_percent ?? 0}%</td>
                    <td className="py-2">{f.plaque_type}</td>
                    <td className="py-2">{f.calcium_score ?? 0}</td>
                    <td className="py-2">
                      {f.confidence != null ? `${Math.round(f.confidence * 100)}%` : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table></div>
            {study.findings.length === 0 && (
              <p className="py-4 text-sm text-muted">{t("study.noFindings")}</p>
            )}
          </div>

          <ReportPanel studyId={study.id} />
        </div>
      </div>
    </div>
  );
}
