"use client";

import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Activity, AlertTriangle, ArrowUpRight, Layers, Plus, Users } from "lucide-react";
import Link from "next/link";
import { UrgencyBadge } from "@/components/StatusBadge";
import { api } from "@/lib/api";
import { useT } from "@/lib/useT";

export default function DashboardPage() {
  const t = useT();
  const stats = useQuery({ queryKey: ["stats"], queryFn: api.dashboardStats });
  const urgent = useQuery({ queryKey: ["urgent"], queryFn: api.urgentStudies });
  const studies = useQuery({ queryKey: ["studies"], queryFn: api.listStudies });

  const cards = [
    { label: t("dashboard.totalPatients"), value: stats.data?.total_patients, icon: Users, tone: "text-accent" },
    { label: t("dashboard.totalStudies"), value: stats.data?.total_studies, icon: Layers, tone: "text-accent-2" },
    { label: t("dashboard.urgent"), value: stats.data?.urgent_count, icon: AlertTriangle, tone: "text-danger" },
    {
      label: t("dashboard.queue"),
      value: stats.data?.by_status
        ? (stats.data.by_status.queued ?? 0) + (stats.data.by_status.processing ?? 0)
        : undefined,
      icon: Activity,
      tone: "text-warn",
    },
  ];

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="eyebrow">{t("dashboard.eyebrow")}</p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight">{t("dashboard.title")}</h1>
          <p className="mt-2 max-w-2xl text-sm text-muted">{t("dashboard.subtitle")}</p>
        </div>
        <div className="flex gap-2">
          <Link href="/studies" className="btn-ghost"><ArrowUpRight className="h-4 w-4" />{t("dashboard.openStudies")}</Link>
          <Link href="/upload" className="btn-primary"><Plus className="h-4 w-4" />{t("dashboard.uploadStudy")}</Link>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map((c, i) => (
          <motion.div
            key={c.label}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="card"
          >
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted">{c.label}</span>
              <c.icon className={`h-5 w-5 ${c.tone}`} />
            </div>
            <div className="mt-3 text-3xl font-semibold">{c.value ?? "—"}</div>
          </motion.div>
        ))}
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.15fr_0.85fr]">
        <section className="card">
          <div className="mb-4 flex items-start justify-between">
            <div>
              <div className="flex items-center gap-2"><AlertTriangle className="h-5 w-5 text-danger" /><h2 className="text-lg font-medium">{t("dashboard.urgent")}</h2></div>
              <p className="mt-1 text-xs text-muted">{t("dashboard.urgentHint")}</p>
            </div>
            <Link href="/studies" className="text-xs text-accent hover:underline">{t("common.viewAll")}</Link>
          </div>
          {urgent.isError ? <p className="text-sm text-danger">{t("common.error")}</p> : urgent.data && urgent.data.length > 0 ? (
            <ul className="divide-y divide-border">
              {urgent.data.map((s) => (
                <li key={s.id}>
                  <Link href={`/studies/${s.id}`} className="flex items-center justify-between gap-4 py-3 hover:text-accent">
                    <span className="min-w-0"><span className="block truncate font-medium">{s.patient.full_name}</span><span className="text-xs text-muted">{s.patient.mrn} · {s.description ?? "CCTA"}</span></span>
                    <UrgencyBadge urgency={s.urgency} />
                  </Link>
                </li>
              ))}
            </ul>
          ) : <p className="py-6 text-sm text-muted">{t("dashboard.noUrgent")}</p>}
        </section>

        <section className="card">
          <div className="mb-4 flex items-start justify-between">
            <div><h2 className="text-lg font-medium">{t("dashboard.recent")}</h2><p className="mt-1 text-xs text-muted">{t("dashboard.recentHint")}</p></div>
            <Link href="/studies" className="text-xs text-accent hover:underline">{t("common.viewAll")}</Link>
          </div>
          {studies.isError ? <p className="text-sm text-danger">{t("common.error")}</p> : studies.data && studies.data.length > 0 ? (
            <ul className="divide-y divide-border">
              {studies.data.slice(0, 5).map((s) => <li key={s.id}><Link href={`/studies/${s.id}`} className="flex items-center justify-between gap-3 py-3 hover:text-accent"><span className="min-w-0 truncate text-sm">{s.patient.full_name}</span><span className="shrink-0 text-xs text-muted">{new Date(s.created_at).toLocaleDateString()}</span></Link></li>)}
            </ul>
          ) : <p className="py-6 text-sm text-muted">{t("dashboard.noRecent")}</p>}
        </section>
      </div>
      <p className="text-[11px] text-muted">{t("common.lastUpdate")}</p>
    </div>
  );
}
