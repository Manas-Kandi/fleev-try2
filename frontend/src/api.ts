const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  });
  if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
  return res.json();
}

export const Goals = {
  list: () => api<any[]>(`/goals`),
  create: (data: { title: string; description?: string; priority?: number }) => api<{ id: number }>(`/goals`, { method: 'POST', body: JSON.stringify(data) }),
  plan: (id: number) => api(`/goals/${id}/plan`, { method: 'POST' }),
  run: (id: number) => api(`/goals/${id}/run`, { method: 'POST' }),
};

export const Tools = {
  list: () => api<any[]>(`/tools`),
};

export const Activity = {
  list: () => api<any[]>(`/activity`),
};

export const Approvals = {
  list: (status?: string) => api<any[]>(`/approvals${status ? `?status=${status}` : ''}`),
  approve: (id: number) => api(`/approvals/${id}/approve`, { method: 'POST', body: JSON.stringify({ decided_by: 'supervisor' }) }),
  deny: (id: number) => api(`/approvals/${id}/deny`, { method: 'POST', body: JSON.stringify({ decided_by: 'supervisor' }) }),
};

