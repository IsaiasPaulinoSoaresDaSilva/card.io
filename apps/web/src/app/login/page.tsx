"use client";

import { motion } from "framer-motion";
import { Activity, ArrowRight, ShieldCheck } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import { LocaleToggle } from "@/components/LocaleToggle";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";
import { useT } from "@/lib/useT";

export default function LoginPage() {
  const t = useT();
  const router = useRouter();
  const setTokens = useAppStore((s) => s.setTokens);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(false);
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError(false);
    setLoading(true);
    try {
      const tokens = await api.login(email, password);
      setTokens(tokens.access_token, tokens.refresh_token);
      router.push("/dashboard");
    } catch {
      setError(true);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="grid min-h-screen lg:grid-cols-[1.05fr_0.95fr]">
      <div className="relative hidden overflow-hidden border-r border-border bg-surface p-12 lg:flex lg:flex-col lg:justify-between">
        <div className="absolute -right-32 -top-32 h-96 w-96 rounded-full bg-accent/10 blur-3xl" />
        <div className="relative"><div className="flex items-center gap-2"><Activity className="h-7 w-7 text-accent" /><span className="text-xl font-semibold tracking-tight">{t("app.name")}</span></div><p className="eyebrow mt-24">Clinical work center</p><h1 className="mt-4 max-w-xl text-5xl font-semibold leading-[1.05] tracking-[-0.04em]">Leia exames complexos com mais contexto e menos fricção.</h1><p className="mt-6 max-w-lg text-base leading-7 text-muted">Uma estação de apoio para organizar estudos de CCTA, acompanhar o processamento e revisar sugestões assistidas por IA.</p></div>
        <div className="relative flex items-start gap-3 rounded-2xl border border-accent/15 bg-accent/5 p-4"><ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-accent" /><p className="text-xs leading-5 text-muted">{t("disclaimer.full")}</p></div>
      </div>
      <div className="flex min-h-screen items-center justify-center p-4 sm:p-8">
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md"
      >
        <div className="mb-6 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Activity className="h-6 w-6 text-accent" />
            <span className="text-xl font-semibold">{t("app.name")}</span>
          </div>
          <LocaleToggle />
        </div>
        <p className="mb-8 text-sm leading-6 text-muted">{t("app.tagline")}</p>

        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="mb-1 block text-xs text-muted">{t("auth.email")}</label>
            <input
              className="input"
              type="email"
              placeholder="nome@instituicao.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="mb-1 block text-xs text-muted">{t("auth.password")}</label>
            <input
              className="input"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
          {error && <p className="text-sm text-danger">{t("auth.error")}</p>}
          <button className="btn-primary w-full" disabled={loading}>
            {loading ? t("auth.signingIn") : <>{t("auth.login")}<ArrowRight className="h-4 w-4" /></>}
          </button>
        </form>

        <div className="mt-6">
          <DisclaimerBanner />
        </div>
      </motion.div>
      </div>
    </div>
  );
}
