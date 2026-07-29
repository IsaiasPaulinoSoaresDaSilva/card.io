"use client";

import { useAppStore } from "@/lib/store";
import { cn } from "@/lib/utils";

export function LocaleToggle() {
  const locale = useAppStore((s) => s.locale);
  const setLocale = useAppStore((s) => s.setLocale);
  return (
    <div className="flex items-center rounded-lg border border-border text-xs">
      {(["pt", "en"] as const).map((l) => (
        <button
          key={l}
          onClick={() => setLocale(l)}
          className={cn(
            "px-2.5 py-1 uppercase transition-colors",
            locale === l ? "bg-accent text-bg font-semibold" : "text-muted",
          )}
        >
          {l}
        </button>
      ))}
    </div>
  );
}
