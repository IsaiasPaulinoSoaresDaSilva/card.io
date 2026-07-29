"use client";

import { useQuery } from "@tanstack/react-query";
import { AlertCircle, Clock3, Loader2, RefreshCw } from "lucide-react";
import Link from "next/link";
import { api } from "@/lib/api";
import { StatusBadge } from "@/components/StatusBadge";
import { useT } from "@/lib/useT";

const ACTIVE = new Set(["queued", "processing"]);

export default function QueuePage() {
  const t = useT();
  const query = useQuery({ queryKey: ["queue"], queryFn: api.listStudies, refetchInterval: 5000 });
  const studies = query.data ?? [];
  const pending = studies.filter((study) => study.status === "queued");
  const active = studies.filter((study) => study.status === "processing");
  const failed = studies.filter((study) => study.status === "failed");
  const queued = studies.filter((study) => ACTIVE.has(study.status));

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="eyebrow">{t("queue.eyebrow")}</p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight">{t("queue.title")}</h1>
          <p className="mt-2 max-w-2xl text-sm text-muted">{t("queue.subtitle")}</p>
        </div>
        <button className="btn-ghost" onClick={() => query.refetch()} disabled={query.isFetching}>
          <RefreshCw className={query.isFetching ? "h-4 w-4 animate-spin" : "h-4 w-4"} />
          {t("queue.refresh")}
        </button>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="card"><div className="flex items-center justify-between"><span className="section-label">{t("queue.active")}</span><Loader2 className="h-4 w-4 text-accent" /></div><p className="mt-3 text-3xl font-semibold">{active.length}</p></div>
        <div className="card"><div className="flex items-center justify-between"><span className="section-label">{t("queue.pending")}</span><Clock3 className="h-4 w-4 text-accent-2" /></div><p className="mt-3 text-3xl font-semibold">{pending.length}</p></div>
        <div className="card"><div className="flex items-center justify-between"><span className="section-label">{t("queue.failed")}</span><AlertCircle className="h-4 w-4 text-danger" /></div><p className="mt-3 text-3xl font-semibold">{failed.length}</p></div>
      </div>

      <div className="card overflow-hidden p-0">
        {query.isError && <div className="p-6 text-sm text-danger">{t("common.error")}</div>}
        {!query.isLoading && !query.isError && queued.length === 0 && <div className="p-10 text-center"><Clock3 className="mx-auto h-8 w-8 text-muted" /><p className="mt-3 font-medium">{t("queue.empty")}</p><p className="mt-1 text-sm text-muted">{t("queue.emptyHint")}</p></div>}
        {queued.length > 0 && <div className="divide-y divide-border">{queued.map((study) => <Link key={study.id} href={`/studies/${study.id}`} className="flex flex-col gap-3 p-5 transition-colors hover:bg-surface-2/60 sm:flex-row sm:items-center sm:justify-between"><div className="min-w-0"><p className="truncate font-medium">{study.patient.full_name}</p><p className="mt-1 text-xs text-muted">{study.patient.mrn} · {study.description ?? "CCTA"} · {t("queue.received")} {new Date(study.created_at).toLocaleString()}</p></div><div className="flex items-center gap-3"><StatusBadge status={study.status} /><span className="text-xs font-medium text-accent">{t("common.open")}</span></div></Link>)}</div>}
      </div>
      <p className="text-[11px] text-muted">{t("common.lastUpdate")}</p>
    </div>
  );
}
