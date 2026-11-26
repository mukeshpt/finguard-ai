import type {
  AuthResponse,
  DashboardStats,
  InvestigationDetail,
  InvestigationReport,
  InvestigationSummary,
  KnowledgeSource,
  SystemCapabilities,
  User,
} from '@/types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api';
const TOKEN_STORAGE_KEY = 'finguard_access_token';

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (errBody?.detail) {
        message = typeof errBody.detail === 'string' ? errBody.detail : JSON.stringify(errBody.detail);
      }
    } catch {
      // keep fallback
    }
    throw new Error(message);
  }

  return res.json() as Promise<T>;
}

export const api = {
  // System
  getCapabilities: () => request<SystemCapabilities>('/system/capabilities'),

  // Auth
  register: (payload: { name: string; email: string; password: string }) =>
    request<AuthResponse>('/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (payload: { email: string; password: string }) =>
    request<AuthResponse>('/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  demoLogin: () => request<AuthResponse>('/auth/demo-login', { method: 'POST' }),
  logout: () => request<{ message: string }>('/auth/logout', { method: 'POST' }),
  getMe: () => request<User>('/auth/me'),
  updateProfile: (payload: { name?: string; preferred_ai_provider?: string }) =>
    request<User>('/auth/profile', { method: 'PATCH', body: JSON.stringify(payload) }),
  changePassword: (payload: { current_password: string; new_password: string }) =>
    request<{ message: string }>('/auth/change-password', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  getAccountStats: () =>
    request<{
      total_investigations: number;
      saved_investigations: number;
      total_claims_checked: number;
      total_reports: number;
      active_sessions: number;
    }>('/auth/stats'),

  // Investigations
  previewAnalyze: (content: string) =>
    request<{
      analysis_mode: string;
      limitations: string[];
      disclaimer: string;
      claims: Array<{
        claim_text: string;
        category: string;
        verdict: string;
        confidence_score: number;
        explanation: string;
        what_is_accurate?: string | null;
        what_is_inaccurate?: string | null;
        spans: InvestigationDetail['claims'][0]['spans'];
        math_checks: InvestigationDetail['claims'][0]['math_checks'];
        manipulation_flags: InvestigationDetail['claims'][0]['manipulation_flags'];
        evidence: InvestigationDetail['claims'][0]['evidence'];
      }>;
    }>('/investigations/preview-analyze', {
      method: 'POST',
      body: JSON.stringify({ input_type: 'text', content }),
    }),

  analyzeClaim: (payload: {
    input_type: 'text' | 'url' | 'video';
    content: string;
    title?: string;
    ai_provider_override?: string;
  }) =>
    request<InvestigationDetail>('/investigations/analyze', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  analyzeUpload: (formData: FormData) =>
    request<InvestigationDetail>('/investigations/analyze-upload', {
      method: 'POST',
      body: formData,
    }),

  listInvestigations: (params?: { verdict?: string; category?: string; saved_only?: boolean; search?: string }) => {
    const sp = new URLSearchParams();
    if (params?.verdict && params.verdict !== 'All') sp.set('verdict', params.verdict);
    if (params?.category && params.category !== 'All') sp.set('category', params.category);
    if (params?.saved_only) sp.set('saved_only', 'true');
    if (params?.search) sp.set('search', params.search);
    const qs = sp.toString();
    return request<InvestigationSummary[]>(`/investigations${qs ? `?${qs}` : ''}`);
  },

  listDemos: () => request<InvestigationSummary[]>('/investigations/demos'),
  getInvestigation: (id: string) => request<InvestigationDetail>(`/investigations/${id}`),
  toggleSaveInvestigation: (id: string) =>
    request<{ id: string; is_saved: boolean }>(`/investigations/${id}/save`, { method: 'POST' }),
  deleteInvestigation: (id: string) =>
    request<{ deleted: boolean; id: string }>(`/investigations/${id}`, { method: 'DELETE' }),

  // Reports
  listReports: (savedOnly = false) =>
    request<InvestigationReport[]>(`/reports${savedOnly ? '?saved_only=true' : ''}`),
  getReport: (id: string) => request<InvestigationReport>(`/reports/${id}`),
  getSharedReport: (shareToken: string) => request<InvestigationReport>(`/reports/shared/${shareToken}`),
  toggleShareReport: (reportId: string, isShared: boolean) =>
    request<{ is_shared: boolean; share_token: string | null }>(`/reports/${reportId}/share`, {
      method: 'POST',
      body: JSON.stringify({ is_shared: isShared }),
    }),
  exportReportBlob: async (reportId: string, format: 'pdf' | 'markdown' | 'json'): Promise<Blob> => {
    const token = getStoredToken();
    const res = await fetch(`${API_BASE}/reports/${reportId}/export`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: JSON.stringify({ format }),
    });
    if (!res.ok) {
      throw new Error(`Export failed (${res.status})`);
    }
    return res.blob();
  },

  // Evidence Explorer
  listEvidenceSources: (params?: { q?: string; category?: string; jurisdiction?: string }) => {
    const sp = new URLSearchParams();
    if (params?.q) sp.set('q', params.q);
    if (params?.category && params.category !== 'All') sp.set('category', params.category);
    if (params?.jurisdiction && params.jurisdiction !== 'All') sp.set('jurisdiction', params.jurisdiction);
    const qs = sp.toString();
    return request<{
      search_provider: string;
      live_search_enabled: boolean;
      total_sources: number;
      sources: KnowledgeSource[];
    }>(`/evidence/sources${qs ? `?${qs}` : ''}`);
  },

  // Dashboard
  getDashboardStats: () => request<DashboardStats>('/dashboard/stats'),
};
