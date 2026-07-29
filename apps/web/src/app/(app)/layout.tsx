"use client";

import { Activity, ChevronRight, Clock3, LayoutDashboard, ListChecks, LogOut, Menu, Upload, X } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { LocaleToggle } from "@/components/LocaleToggle";
import { useAppStore, useHydrated } from "@/lib/store";
import { useT } from "@/lib/useT";
import { cn } from "@/lib/utils";

export default function AppLayout({ children }: { children: React.ReactNode }) {
  const t = useT();
  const router = useRouter();
  const pathname = usePathname();
  const token = useAppStore((s) => s.accessToken);
  const clearTokens = useAppStore((s) => s.clearTokens);
  const hydrated = useHydrated();
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    if (hydrated && !token) router.replace("/login");
  }, [hydrated, token, router]);

  // Avoid a flash/redirect before the persisted session is restored.
  if (!hydrated) {
    return (
      <div className="flex min-h-screen items-center justify-center text-muted">
        {t("common.loading")}
      </div>
    );
  }

  const nav = [
    { href: "/dashboard", label: t("nav.overview"), icon: LayoutDashboard },
    { href: "/studies", label: t("nav.studies"), icon: ListChecks },
    { href: "/queue", label: t("nav.queue"), icon: Clock3, hint: t("nav.queueHint") },
    { href: "/upload", label: t("nav.upload"), icon: Upload, hint: t("nav.uploadHint") },
  ];

  const pageTitle = pathname.startsWith("/studies/")
    ? t("nav.workspace")
    : pathname.startsWith("/studies")
      ? t("nav.studies")
      : pathname.startsWith("/upload")
        ? t("nav.upload")
        : pathname.startsWith("/queue")
          ? t("nav.queue")
        : t("nav.dashboard");

  function go(href: string) {
    setMobileOpen(false);
    router.push(href);
  }

  return (
    <div className="flex min-h-screen">
      <aside className={cn(
        "fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-border bg-surface p-4 shadow-2xl shadow-black/30 transition-transform lg:static lg:w-64 lg:translate-x-0 lg:shadow-none",
        mobileOpen ? "translate-x-0" : "-translate-x-full",
      )}>
        <div className="mb-10 flex items-center justify-between px-2">
          <button onClick={() => go("/dashboard")} className="flex items-center gap-2" aria-label={t("nav.dashboard")}>
          <Activity className="h-6 w-6 text-accent" />
            <span className="text-lg font-semibold tracking-tight">{t("app.name")}</span>
          </button>
          <button className="rounded-lg p-2 text-muted hover:bg-surface-2 lg:hidden" onClick={() => setMobileOpen(false)} aria-label={t("nav.closeMenu")}>
            <X className="h-4 w-4" />
          </button>
        </div>
        <p className="section-label mb-2 px-3">{t("nav.section.worklist")}</p>
        <nav className="flex flex-1 flex-col gap-1">
          {nav.map(({ href, label, icon: Icon, hint }) => (
            <Link
              key={href}
              href={href}
              onClick={() => setMobileOpen(false)}
              className={cn(
                "group flex items-center gap-3 rounded-xl px-3 py-3 text-sm transition-colors",
                pathname.startsWith(href)
                  ? "bg-accent/12 text-accent"
                  : "text-muted hover:bg-surface-2",
              )}
            >
              <Icon className="h-4 w-4" />
              <span className="flex-1">
                <span className="block font-medium">{label}</span>
                {hint && <span className="mt-0.5 block text-[10px] text-slate-500">{hint}</span>}
              </span>
              <ChevronRight className="h-3.5 w-3.5 opacity-0 transition-opacity group-hover:opacity-100" />
            </Link>
          ))}
        </nav>
        <div className="mb-4 rounded-xl border border-accent/15 bg-accent/5 p-3">
          <p className="text-xs font-medium text-accent">{t("nav.online")}</p>
          <p className="mt-1 text-[11px] leading-4 text-muted">{t("nav.role")}</p>
        </div>
        <button
          onClick={() => {
            clearTokens();
            router.replace("/login");
          }}
          className="flex items-center gap-3 rounded-xl px-3 py-3 text-sm text-muted hover:bg-surface-2"
        >
          <LogOut className="h-4 w-4" />
          {t("auth.logout")}
        </button>
      </aside>
      {mobileOpen && <button className="fixed inset-0 z-30 bg-black/60 lg:hidden" onClick={() => setMobileOpen(false)} aria-label={t("nav.closeMenu")} />}

      <main className="flex-1">
        <header className="sticky top-0 z-20 flex items-center justify-between gap-4 border-b border-border bg-bg/90 px-4 py-3 backdrop-blur-xl sm:px-6 lg:px-8">
          <div className="flex min-w-0 items-center gap-3">
            <button className="rounded-lg p-2 text-muted hover:bg-surface-2 lg:hidden" onClick={() => setMobileOpen(true)} aria-label={t("nav.mobileMenu")}>
              <Menu className="h-5 w-5" />
            </button>
            <div className="hidden sm:block">
              <p className="section-label">{pageTitle}</p>
            </div>
          </div>
          <div className="max-w-2xl flex-1">
            <DisclaimerBanner />
          </div>
          <LocaleToggle />
        </header>
        <div className="mx-auto max-w-[1600px] p-4 sm:p-6 lg:p-8">{children}</div>
      </main>
    </div>
  );
}
