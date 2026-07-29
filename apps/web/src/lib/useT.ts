"use client";

import { translate } from "./i18n";
import { useAppStore } from "./store";

export function useT() {
  const locale = useAppStore((s) => s.locale);
  return (key: string) => translate(locale, key);
}
