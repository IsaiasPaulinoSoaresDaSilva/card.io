"use client";

import { useEffect, useState } from "react";
import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Locale } from "./i18n";

interface AppState {
  accessToken: string | null;
  refreshToken: string | null;
  locale: Locale;
  setTokens: (access: string, refresh: string) => void;
  clearTokens: () => void;
  setLocale: (locale: Locale) => void;
}

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      locale: "pt",
      setTokens: (accessToken, refreshToken) => set({ accessToken, refreshToken }),
      clearTokens: () => set({ accessToken: null, refreshToken: null }),
      setLocale: (locale) => set({ locale }),
    }),
    { name: "cardio-app" },
  ),
);

/**
 * True once the persisted store has rehydrated from localStorage. Guard
 * auth-dependent redirects on this so a refresh / direct link doesn't bounce an
 * authenticated user to /login before their token is restored.
 */
export function useHydrated(): boolean {
  const persistApi = useAppStore.persist;
  const [hydrated, setHydrated] = useState(() => persistApi?.hasHydrated?.() ?? false);
  useEffect(() => {
    if (!persistApi) return undefined;
    const unsub = persistApi.onFinishHydration(() => setHydrated(true));
    setHydrated(persistApi.hasHydrated());
    return unsub;
  }, []);
  return hydrated;
}
