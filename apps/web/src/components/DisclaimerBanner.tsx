"use client";

import { AlertTriangle } from "lucide-react";
import { useT } from "@/lib/useT";

export function DisclaimerBanner({ full = false }: { full?: boolean }) {
  const t = useT();
  return (
    <div className="flex items-start gap-2 rounded-xl border border-warn/40 bg-warn/10 px-3 py-2 text-xs text-warn">
      <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
      <span>{full ? t("disclaimer.full") : t("disclaimer.short")}</span>
    </div>
  );
}
