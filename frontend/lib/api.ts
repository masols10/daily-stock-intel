const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL ??
  (typeof window === 'undefined' ? 'http://localhost:8000' : `${window.location.protocol}//${window.location.hostname}:8000`);

export type Holding = {
  id: number;
  ticker: string;
  quantity: number;
  avg_cost: number;
  notes?: string | null;
  created_at: string;
  updated_at: string;
};

export type DashboardPayload = {
  generated_at: string;
  portfolio_summary: {
    invested_cost: number;
    market_value: number;
    unrealized_pnl: number;
    unrealized_pnl_pct: number | null;
    holdings_count: number;
  };
  holdings: Array<{
    holding: Holding;
    current_price: number | null;
    previous_close: number | null;
    day_change_pct: number | null;
    market_value: number | null;
    unrealized_pnl: number | null;
    unrealized_pnl_pct: number | null;
    ma20: number | null;
    ma50: number | null;
    rsi14: number | null;
    data_status: string;
    data_message?: string | null;
  }>;
  benchmarks: Array<{
    symbol: string;
    name: string;
    price: number | null;
    change_pct: number | null;
    data_status: string;
  }>;
  news: Array<{
    scope: string;
    ticker?: string | null;
    title: string;
    link: string;
    source?: string | null;
    published?: string | null;
    summary: string;
  }>;
  recommendations: Array<{
    ticker: string;
    action: 'BUY' | 'HOLD' | 'REDUCE' | 'SELL' | 'WATCH';
    confidence: 'LOW' | 'MEDIUM' | 'HIGH';
    rationale: string[];
    risk_note: string;
  }>;
  watchlist_ideas: Array<{
    ticker: string;
    score: number;
    thesis: string;
    trend: string;
    risk_flag: string;
  }>;
  disclaimer: string;
};

export type DigestPreview = {
  subject: string;
  text_body: string;
  html_body: string;
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
    cache: 'no-store',
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed: ${res.status}`);
  }
  if (res.status === 204) {
    return undefined as T;
  }
  return (await res.json()) as T;
}

export const api = {
  listHoldings: () => request<Holding[]>('/portfolio'),
  createHolding: (payload: { ticker: string; quantity: number; avg_cost: number; notes?: string }) =>
    request<Holding>('/portfolio', { method: 'POST', body: JSON.stringify(payload) }),
  deleteHolding: (id: number) => request<void>(`/portfolio/${id}`, { method: 'DELETE' }),
  dashboard: () => request<DashboardPayload>('/intelligence/dashboard'),
  previewDigest: () => request<DigestPreview>('/intelligence/digest/preview', { method: 'POST' }),
  sendDigest: (recipient_email?: string) =>
    request<{ sent: boolean; recipient_email?: string | null; message: string }>('/intelligence/digest/send', {
      method: 'POST',
      body: JSON.stringify({ recipient_email }),
    }),
};
