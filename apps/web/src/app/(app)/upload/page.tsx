"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Check, FileArchive, LockKeyhole, UploadCloud } from "lucide-react";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { api } from "@/lib/api";
import { useT } from "@/lib/useT";
import { cn } from "@/lib/utils";

export default function UploadPage() {
  const t = useT();
  const router = useRouter();
  const qc = useQueryClient();
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  const upload = useMutation({
    mutationFn: (file: File) => api.uploadStudy(file),
    onSuccess: (study) => {
      qc.invalidateQueries({ queryKey: ["studies"] });
      router.push(`/studies/${study.id}`);
    },
  });

  function handleFile(files: FileList | null) {
    if (files && files[0]) upload.mutate(files[0]);
  }

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      <div>
        <p className="eyebrow">{t("upload.eyebrow")}</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">{t("upload.title")}</h1>
        <p className="mt-2 max-w-2xl text-sm text-muted">{t("upload.subtitle")}</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.35fr_0.65fr]">
        <div
          role="button"
          tabIndex={0}
          aria-label={t("upload.drop")}
          onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") inputRef.current?.click(); }}
          onClick={() => inputRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => { e.preventDefault(); setDragging(false); handleFile(e.dataTransfer.files); }}
          className={cn("card flex min-h-[320px] cursor-pointer flex-col items-center justify-center gap-4 border-dashed text-center transition-colors", dragging && "border-accent bg-accent/5")}
        >
          <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-accent/10"><UploadCloud className="h-8 w-8 text-accent" /></div>
          <div><p className="font-medium">{t("upload.drop")}</p><p className="mt-2 text-xs text-muted">{t("upload.supported")}</p></div>
          <span className="btn-primary">{t("upload.choose")}</span>
          <p className="text-[11px] text-muted">{t("upload.fileHint")}</p>
          <input ref={inputRef} type="file" accept=".dcm,.zip,application/dicom,application/zip" className="hidden" onChange={(e) => handleFile(e.target.files)} />
        </div>

        <div className="card space-y-5">
          <div><p className="section-label">{t("upload.nextSteps")}</p><p className="mt-2 text-sm text-muted">{t("upload.subtitle")}</p></div>
          <ol className="space-y-4">
            {[t("upload.step1"), t("upload.step2"), t("upload.step3")].map((step, i) => <li key={step} className="flex gap-3"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-accent/15 text-xs font-semibold text-accent">{i + 1}</span><span className="text-sm leading-5 text-slate-300">{step}</span></li>)}
          </ol>
          <div className="flex gap-3 rounded-xl border border-accent/15 bg-accent/5 p-3"><LockKeyhole className="h-4 w-4 shrink-0 text-accent" /><p className="text-xs leading-5 text-muted">{t("disclaimer.short")}</p></div>
        </div>
      </div>

      {upload.isPending && <p className="text-sm text-warn">{t("upload.sending")}</p>}
      {upload.isSuccess && <p className="flex items-center gap-2 text-sm text-accent"><Check className="h-4 w-4" />{t("upload.success")}</p>}
      {upload.isError && (
        <div className="flex items-center gap-2 rounded-xl border border-danger/30 bg-danger/10 p-3 text-sm text-danger"><FileArchive className="h-4 w-4" />{(upload.error as Error).message}</div>
      )}
    </div>
  );
}
