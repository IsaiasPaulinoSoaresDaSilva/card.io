"use client";

import { useAppStore } from "./store";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const PREFIX = "/api/v1";

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  withPrefix = true,
): Promise<T> {
  const token = useAppStore.getState().accessToken;
  const headers = new Headers(options.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (!(options.body instanceof FormData) && options.body) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${BASE}${withPrefix ? PREFIX : ""}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 401) {
    useAppStore.getState().clearTokens();
    throw new ApiError(401, "Unauthorized");
  }
  if (!res.ok) {
    const detail = await res.json().catch(() => ({}));
    throw new ApiError(res.status, detail.detail ?? res.statusText);
  }
  if (res.status === 204) return undefined as T;
  const ct = res.headers.get("content-type") ?? "";
  if (!ct.includes("application/json")) return (await res.blob()) as T;
  return res.json();
}

export const api = {
  async login(email: string, password: string) {
    const form = new URLSearchParams({ username: email, password });
    const res = await fetch(`${BASE}${PREFIX}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: form,
    });
    if (!res.ok) throw new ApiError(res.status, "login_failed");
    return res.json() as Promise<{ access_token: string; refresh_token: string }>;
  },
  me: () => request<User>("/auth/me"),
  dashboardStats: () => request<DashboardStats>("/dashboard/stats"),
  urgentStudies: () => request<Study[]>("/dashboard/urgent"),
  listStudies: () => request<Study[]>("/studies"),
  getStudy: (id: string) => request<StudyDetail>(`/studies/${id}`),
  reprocess: (id: string) =>
    request<Study>(`/studies/${id}/reprocess`, { method: "POST" }),
  uploadStudy: (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return request<Study>("/studies/upload", { method: "POST", body: fd });
  },
  updateFinding: (id: string, body: Partial<Finding>) =>
    request<Finding>(`/studies/findings/${id}`, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),
  seriesInstances: (id: string) =>
    request<{ instances: { key: string; url: string }[] }>(
      `/studies/series/${id}/instances`,
    ),
  generateReport: (studyId: string) =>
    request<Report>("/reports/generate", {
      method: "POST",
      body: JSON.stringify({ study_id: studyId }),
    }),
  updateReport: (id: string, body: Partial<Report>) =>
    request<Report>(`/reports/${id}`, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),
  reportPdfUrl: (id: string) => `${BASE}${PREFIX}/reports/${id}/pdf`,
};

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: string;
}

export interface DashboardStats {
  total_patients: number;
  total_studies: number;
  by_status: Record<string, number>;
  urgent_count: number;
}

export interface Patient {
  id: string;
  mrn: string;
  full_name: string;
  sex: string | null;
}

export interface Study {
  id: string;
  study_instance_uid: string;
  description: string | null;
  modality: string | null;
  status: string;
  urgency: string;
  created_at: string;
  patient: Patient;
}

export interface Finding {
  id: string;
  vessel: string;
  stenosis_percent: number | null;
  plaque_type: string;
  calcium_score: number | null;
  high_risk_features: boolean;
  description: string | null;
  confidence: number | null;
  physician_edited: boolean;
}

export interface Prediction {
  id: string;
  model_name: string;
  model_version: string;
  cad_rads: string | null;
  suggested_urgency: string;
  overall_confidence: number | null;
  raw_output: Record<string, unknown>;
}

export interface Series {
  id: string;
  series_instance_uid: string;
  description: string | null;
  instance_count: number;
  thumbnail_key: string | null;
}

export interface StudyDetail extends Study {
  series: Series[];
  findings: Finding[];
  predictions: Prediction[];
}

export interface Report {
  id: string;
  study_id: string;
  status: string;
  ai_summary: string | null;
  physician_notes: string | null;
  content: Record<string, unknown>;
  pdf_key: string | null;
}
