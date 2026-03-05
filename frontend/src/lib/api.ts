/**
 * Prism API client — typed wrapper around fetch for backend communication.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "/api/v1";

interface RequestOptions {
  method?: string;
  body?: unknown;
  token?: string;
}

async function request<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (opts.token) {
    headers["Authorization"] = `Bearer ${opts.token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    method: opts.method || "GET",
    headers,
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || "Request failed");
  }

  return res.json();
}

// ── Auth ────────────────────────────────────────────────────────────────────

export interface LoginResponse {
  access_token: string;
  user_id: string;
  tenant_id: string;
  role: string;
}

export const auth = {
  login: (email: string, password: string) =>
    request<LoginResponse>("/auth/login", {
      method: "POST",
      body: { email, password },
    }),

  register: (data: { email: string; password: string; full_name: string; tenant_slug: string }) =>
    request<LoginResponse>("/auth/register", { method: "POST", body: data }),
};

// ── Dashboard ───────────────────────────────────────────────────────────────

export interface DashboardOverview {
  competitors_tracked: number;
  pending_suggestions: number;
  latest_report: {
    id: string | null;
    title: string | null;
    summary: string | null;
    created_at: string | null;
  };
  recent_activity: Array<{
    agent: string;
    status: string;
    started_at: string | null;
  }>;
}

export const dashboard = {
  overview: (token: string) =>
    request<DashboardOverview>("/dashboard/overview", { token }),

  trends: (token: string) =>
    request<Record<string, Array<{ date: string; platform: string; followers: number | null }>>>(
      "/dashboard/competitor-trends",
      { token }
    ),
};

// ── Competitors ─────────────────────────────────────────────────────────────

export interface Competitor {
  id: string;
  name: string;
  instagram_handle: string | null;
  linkedin_url: string | null;
  website_url: string | null;
  is_active: boolean;
}

export const competitors = {
  list: (token: string) => request<Competitor[]>("/competitors", { token }),

  add: (token: string, data: Partial<Competitor>) =>
    request<Competitor>("/competitors", { method: "POST", body: data, token }),

  remove: (token: string, id: string) =>
    request<void>(`/competitors/${id}`, { method: "DELETE", token }),
};

// ── Intelligence ────────────────────────────────────────────────────────────

export interface Report {
  id: string;
  title: string;
  report_type: string;
  status: string;
  summary: string | null;
  google_doc_url: string | null;
  created_at: string;
}

export interface Suggestion {
  id: string;
  platform: string;
  suggestion_type: string;
  title: string;
  description: string | null;
  priority: string;
  status: string;
  ai_reasoning: string | null;
  metadata: Record<string, unknown> | null;
}

export const intelligence = {
  runPipeline: (token: string, reportType = "weekly", planningDays = 14) =>
    request<{ status: string; report_id: string }>("/intelligence/run", {
      method: "POST",
      body: { report_type: reportType, planning_days: planningDays },
      token,
    }),

  reports: (token: string) =>
    request<Report[]>("/intelligence/reports", { token }),

  report: (token: string, id: string) =>
    request<Report & { full_content: Record<string, unknown> }>(`/intelligence/reports/${id}`, { token }),

  suggestions: (token: string, status?: string) =>
    request<Suggestion[]>(
      `/intelligence/suggestions${status ? `?status_filter=${status}` : ""}`,
      { token }
    ),

  updateSuggestionStatus: (token: string, id: string, newStatus: string) =>
    request<void>(`/intelligence/suggestions/${id}/status?new_status=${newStatus}`, {
      method: "PATCH",
      token,
    }),
};
