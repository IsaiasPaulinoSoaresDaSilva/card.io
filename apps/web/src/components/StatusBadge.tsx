import { cn } from "@/lib/utils";
import { useT } from "@/lib/useT";

const STATUS_STYLES: Record<string, string> = {
  uploaded: "bg-slate-500/20 text-slate-300",
  queued: "bg-accent-2/20 text-accent-2",
  processing: "bg-warn/20 text-warn",
  analyzed: "bg-accent/20 text-accent",
  failed: "bg-danger/20 text-danger",
};

const URGENCY_STYLES: Record<string, string> = {
  routine: "bg-slate-500/20 text-slate-300",
  priority: "bg-warn/20 text-warn",
  urgent: "bg-danger/20 text-danger",
};

export function StatusBadge({ status }: { status: string }) {
  const t = useT();
  return (
    <span className={cn("badge", STATUS_STYLES[status] ?? "bg-slate-500/20")}>
      {t(`status.${status}`)}
    </span>
  );
}

export function UrgencyBadge({ urgency }: { urgency: string }) {
  const t = useT();
  return (
    <span className={cn("badge", URGENCY_STYLES[urgency] ?? "bg-slate-500/20")}>
      {t(`urgency.${urgency}`)}
    </span>
  );
}
