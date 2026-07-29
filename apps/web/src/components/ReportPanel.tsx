"use client";

import { useMutation } from "@tanstack/react-query";
import { AlertTriangle, Check, Download, FileText, Save } from "lucide-react";
import { useState } from "react";
import { api, type Report } from "@/lib/api";
import { useAppStore } from "@/lib/store";
import { useT } from "@/lib/useT";

export function ReportPanel({ studyId }: { studyId: string }) {
  const t = useT();
  const token = useAppStore((s) => s.accessToken);
  const [report, setReport] = useState<Report | null>(null);
  const [notes, setNotes] = useState("");

  const generate = useMutation({
    mutationFn: () => api.generateReport(studyId),
    onSuccess: (r) => {
      setReport(r);
      setNotes(r.physician_notes ?? "");
    },
  });

  const save = useMutation({
    mutationFn: () =>
      api.updateReport(report!.id, { physician_notes: notes }),
    onSuccess: (r) => setReport(r),
  });

  async function downloadPdf() {
    if (!report) return;
    const res = await fetch(api.reportPdfUrl(report.id), {
      headers: { Authorization: `Bearer ${token}` },
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `report-${report.id}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  }

  if (!report) {
    return <div className="card space-y-4"><div className="flex items-start gap-3"><FileText className="mt-0.5 h-5 w-5 text-accent" /><div><p className="eyebrow">{t("report.eyebrow")}</p><h3 className="mt-1 text-lg font-medium">{t("report.title")}</h3><p className="mt-2 text-sm text-muted">{t("report.generateHint")}</p></div></div><div className="flex items-start gap-2 rounded-xl border border-warn/30 bg-warn/10 p-3 text-xs leading-5 text-warn"><AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />{t("report.disclaimer")}</div>{generate.isError && <p className="text-sm text-danger">{t("report.generateError")}</p>}<button className="btn-primary" onClick={() => generate.mutate()} disabled={generate.isPending}><FileText className="h-4 w-4" />{generate.isPending ? t("common.loading") : t("study.generateReport")}</button></div>;
  }

  return (
    <div className="card space-y-4">
      <div className="flex items-start justify-between gap-3">
        <div><p className="eyebrow">{t("report.eyebrow")}</p><h3 className="mt-1 text-lg font-medium">{t("report.title")}</h3></div>
        <button className="btn-ghost text-xs" onClick={downloadPdf}>
          <Download className="h-4 w-4" />
          {t("report.exportPdf")}
        </button>
      </div>

      <div className="flex items-start gap-2 rounded-xl border border-warn/30 bg-warn/10 p-3 text-xs leading-5 text-warn"><AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />{t("report.disclaimer")}</div>

      <div>
        <p className="mb-1 text-xs text-muted">{t("report.aiSummary")}</p>
        <p className="rounded-xl bg-surface-2 p-3 text-sm">{report.ai_summary}</p>
      </div>

      <div>
        <p className="mb-1 text-xs text-muted">{t("report.notes")}</p>
        <textarea
          className="input min-h-24"
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
        />
      </div>

      <button
        className="btn-primary"
        onClick={() => save.mutate()}
        disabled={save.isPending}
      >
        {save.isSuccess ? <Check className="h-4 w-4" /> : <Save className="h-4 w-4" />}
        {save.isSuccess ? t("report.saveSuccess") : t("report.save")}
      </button>
      {save.isError && <p className="text-sm text-danger">{t("report.saveError")}</p>}
    </div>
  );
}
