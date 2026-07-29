"use client";

import { useQuery } from "@tanstack/react-query";
import { Filter, Search, X } from "lucide-react";
import Link from "next/link";
import { useMemo, useState } from "react";
import { StatusBadge, UrgencyBadge } from "@/components/StatusBadge";
import { api } from "@/lib/api";
import { useT } from "@/lib/useT";

export default function StudiesPage() {
  const t = useT();
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("all");
  const [urgency, setUrgency] = useState("all");
  const { data, isLoading } = useQuery({
    queryKey: ["studies"],
    queryFn: api.listStudies,
    refetchInterval: 5000,
  });
  const filtered = useMemo(() => (data ?? []).filter((s) => {
    const term = search.toLowerCase();
    const matchesSearch = !term || s.patient.full_name.toLowerCase().includes(term) || s.patient.mrn.toLowerCase().includes(term);
    return matchesSearch && (status === "all" || s.status === status) && (urgency === "all" || s.urgency === urgency);
  }), [data, search, status, urgency]);

  const hasFilters = Boolean(search || status !== "all" || urgency !== "all");

  return (
    <div className="space-y-6">
      <div>
        <p className="eyebrow">{t("studies.eyebrow")}</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">{t("studies.title")}</h1>
        <p className="mt-2 text-sm text-muted">{t("studies.subtitle")}</p>
      </div>

      <div className="card space-y-3">
        <div className="flex flex-col gap-3 lg:flex-row">
          <label className="relative flex-1">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" />
            <input className="input pl-9" value={search} onChange={(e) => setSearch(e.target.value)} placeholder={t("studies.search")} />
          </label>
          <label className="flex items-center gap-2 rounded-xl border border-border bg-surface-2 px-3">
            <Filter className="h-4 w-4 text-muted" />
            <select aria-label={t("studies.allStatuses")} value={status} onChange={(e) => setStatus(e.target.value)} className="bg-transparent py-2.5 text-sm text-slate-200 outline-none">
              <option value="all">{t("studies.allStatuses")}</option><option value="uploaded">{t("status.uploaded")}</option><option value="queued">{t("status.queued")}</option><option value="processing">{t("status.processing")}</option><option value="analyzed">{t("status.analyzed")}</option><option value="failed">{t("status.failed")}</option>
            </select>
          </label>
          <select aria-label={t("studies.allUrgencies")} value={urgency} onChange={(e) => setUrgency(e.target.value)} className="rounded-xl border border-border bg-surface-2 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-accent">
            <option value="all">{t("studies.allUrgencies")}</option><option value="urgent">{t("urgency.urgent")}</option><option value="priority">{t("urgency.priority")}</option><option value="routine">{t("urgency.routine")}</option>
          </select>
          {hasFilters && <button className="btn-ghost shrink-0" onClick={() => { setSearch(""); setStatus("all"); setUrgency("all"); }}><X className="h-4 w-4" />{t("studies.clearFilters")}</button>}
        </div>
      </div>
      <div className="card overflow-hidden p-0">
        <div className="hidden overflow-x-auto md:block"><table className="w-full text-sm">
          <thead className="border-b border-border text-left text-muted">
            <tr>
              <th className="px-5 py-3">{t("studies.patient")}</th>
              <th className="px-5 py-3">{t("studies.status")}</th>
              <th className="px-5 py-3">{t("studies.urgency")}</th>
              <th className="px-5 py-3">{t("studies.studyDescription")}</th>
              <th className="px-5 py-3">{t("studies.date")}</th>
              <th className="px-5 py-3"><span className="sr-only">{t("studies.openStudy")}</span></th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((s) => (
              <tr key={s.id} className="table-row">
                <td className="px-5 py-3">
                  <Link href={`/studies/${s.id}`} className="hover:text-accent">
                    {s.patient.full_name}
                    <span className="ml-2 text-xs text-muted">{s.patient.mrn}</span>
                  </Link>
                </td>
                <td className="px-5 py-3"><StatusBadge status={s.status} /></td>
                <td className="px-5 py-3"><UrgencyBadge urgency={s.urgency} /></td>
                <td className="px-5 py-3 text-muted">{s.description ?? "CCTA"}</td>
                <td className="px-5 py-3 text-muted">
                  {new Date(s.created_at).toLocaleString()}
                </td>
                <td className="px-5 py-3 text-right"><Link href={`/studies/${s.id}`} className="text-xs font-medium text-accent hover:underline">{t("common.open")}</Link></td>
              </tr>
            ))}
          </tbody>
        </table></div>
        <div className="divide-y divide-border md:hidden">{filtered.map((s) => <Link key={s.id} href={`/studies/${s.id}`} className="block p-4 hover:bg-surface-2/50"><div className="flex items-start justify-between gap-3"><div><p className="font-medium">{s.patient.full_name}</p><p className="mt-1 text-xs text-muted">{s.patient.mrn} · {s.description ?? "CCTA"}</p></div><UrgencyBadge urgency={s.urgency} /></div><div className="mt-3 flex items-center justify-between"><StatusBadge status={s.status} /><span className="text-xs text-muted">{new Date(s.created_at).toLocaleDateString()}</span></div></Link>)}</div>
        {!isLoading && (!data || data.length === 0) && <p className="px-5 py-8 text-center text-sm text-muted">{t("studies.empty")}</p>}
        {!isLoading && data && data.length > 0 && filtered.length === 0 && <p className="px-5 py-8 text-center text-sm text-muted">{t("studies.noMatch")}</p>}
        {isLoading && <p className="px-5 py-8 text-center text-sm text-muted">{t("common.loading")}</p>}
      </div>
    </div>
  );
}
