const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${endpoint}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || 'API Error');
  }
  return res.json();
}

// Dashboard types (match backend DashboardEntityResponse)
export interface CreditScoreSummary {
  total_score: number | null;
  rating: string | null;
  decision: string | null;
  character_score: number | null;
  capacity_score: number | null;
  capital_score: number | null;
  collateral_score: number | null;
  conditions_score: number | null;
}

export interface ExtractionHighlights {
  revenue: number | null;
  ebitda: number | null;
  net_worth: number | null;
  total_debt: number | null;
}

export interface DashboardEntity {
  id: number;
  company_name: string;
  cin: string | null;
  pan: string | null;
  sector: string | null;
  incorporation_date: string | null;
  annual_turnover: number | null;
  loan_type: string | null;
  loan_amount: number | null;
  loan_tenure_months: number | null;
  interest_rate: number | null;
  status: string;
  created_at: string | null;
  updated_at: string | null;
  credit_score: CreditScoreSummary | null;
  report_snippet: string | null;
  extraction_highlights: ExtractionHighlights | null;
}

// Dashboard
export const getDashboardEntities = () => fetchAPI<DashboardEntity[]>('/api/dashboard/entities');

// Entity
export const createEntity = (data: any) => fetchAPI('/api/onboarding/entities', { method: 'POST', body: JSON.stringify(data) });
export const getEntity = (id: number) => fetchAPI(`/api/onboarding/entities/${id}`);
export const updateEntity = (id: number, data: any) => fetchAPI(`/api/onboarding/entities/${id}`, { method: 'PUT', body: JSON.stringify(data) });
export const getSectors = () => fetchAPI<string[]>('/api/onboarding/sectors');
export const getLoanTypes = () => fetchAPI<string[]>('/api/onboarding/loan-types');

// Documents
export const uploadDocument = async (entityId: number, file: File, docType: string) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('doc_type', docType);
  const res = await fetch(`${API_BASE}/api/ingestion/${entityId}/documents`, { method: 'POST', body: formData });
  if (!res.ok) throw new Error('Upload failed');
  return res.json();
};
export const getDocuments = (entityId: number) => fetchAPI(`/api/ingestion/${entityId}/documents`);
export const approveClassification = (entityId: number, docId: number, data?: any) => fetchAPI(`/api/ingestion/${entityId}/documents/${docId}/approve-classification`, { method: 'PUT', body: JSON.stringify(data || {}) });
export const deleteDocument = (entityId: number, docId: number) => fetchAPI(`/api/ingestion/${entityId}/documents/${docId}`, { method: 'DELETE' });

// Extraction
export const extractDocument = (entityId: number, docId: number) => fetchAPI(`/api/extraction/${entityId}/extract/${docId}`, { method: 'POST' });
export const extractAll = (entityId: number) => fetchAPI(`/api/extraction/${entityId}/extract-all`, { method: 'POST' });
export const getExtractions = (entityId: number) => fetchAPI(`/api/extraction/${entityId}/extractions`);
export const updateExtraction = (entityId: number, extractionId: number, data: any) => fetchAPI(`/api/extraction/${entityId}/extractions/${extractionId}`, { method: 'PUT', body: JSON.stringify(data) });
export const getSchemas = (entityId: number) => fetchAPI(`/api/extraction/${entityId}/schemas`);
export const createSchema = (entityId: number, data: any) => fetchAPI(`/api/extraction/${entityId}/schemas`, { method: 'POST', body: JSON.stringify(data) });
export const updateSchema = (entityId: number, schemaId: number, data: any) => fetchAPI(`/api/extraction/${entityId}/schemas/${schemaId}`, { method: 'PUT', body: JSON.stringify(data) });
export const reExtract = (entityId: number, docId: number) => fetchAPI(`/api/extraction/${entityId}/re-extract/${docId}`, { method: 'POST' });

// Analysis - Peers and compare
export interface PeerCandidate {
  id: number;
  company_name: string;
  sector: string | null;
}

export interface PeerSummaryItem {
  id: number;
  company_name: string;
}

export interface CompareScoreResponse {
  id: number | null;
  entity_id: number;
  character_score: number;
  capacity_score: number;
  capital_score: number;
  collateral_score: number;
  conditions_score: number;
  total_score: number;
  rating: string;
  decision: string;
  reasoning: Record<string, string>;
  benchmark_type?: string;
  benchmark_label?: string;
  peer_summary?: PeerSummaryItem[];
  benchmark_character_score?: number | null;
  benchmark_capacity_score?: number | null;
  benchmark_capital_score?: number | null;
  benchmark_collateral_score?: number | null;
  benchmark_conditions_score?: number | null;
}

export const getPeers = (entityId: number) => fetchAPI<PeerCandidate[]>(`/api/analysis/${entityId}/peers`);

export async function computeScoreCompare(
  entityId: number,
  payload: { benchmark: 'industry' | 'competitors'; peer_ids?: number[] }
): Promise<CompareScoreResponse> {
  const res = await fetch(`${API_BASE}/api/analysis/${entityId}/score/compare`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(typeof data.detail === 'string' ? data.detail : data.detail?.message || res.statusText) as Error & { status?: number; code?: string };
    err.status = res.status;
    err.code = typeof data.detail === 'object' && data.detail?.code ? data.detail.code : undefined;
    throw err;
  }
  return data as CompareScoreResponse;
}

export interface RevenueTrendPoint {
  month: string;
  revenue: number;
  industry_revenue?: number;
}

export interface CashFlowVelocityPoint {
  month: string;
  velocity: number;
  industry_velocity?: number;
}

export const getRevenueTrend = (entityId: number, period: string = '6m') =>
  fetchAPI<{ period: string; data: RevenueTrendPoint[]; synthetic?: boolean }>(`/api/analysis/${entityId}/revenue-trend?period=${encodeURIComponent(period)}`);

export const getCashFlowVelocity = (entityId: number, period: string = '6m') =>
  fetchAPI<{ period: string; data: CashFlowVelocityPoint[]; synthetic?: boolean }>(`/api/analysis/${entityId}/cash-flow-velocity?period=${encodeURIComponent(period)}`);

// Stress test / digital twin
export interface StressScoreSnapshot {
  total_score?: number | null;
  rating?: string | null;
  decision?: string | null;
  character_score?: number | null;
  capacity_score?: number | null;
  capital_score?: number | null;
  collateral_score?: number | null;
  conditions_score?: number | null;
}

export interface DebtServicingAbility {
  label: string;
  score: number;
}

export interface DefaultProbability {
  label: string;
  band: string;
  description: string;
}

export interface StressInsightItem {
  type: string;
  title: string;
  detail: string;
  direction: 'worse' | 'better' | 'neutral';
}

export interface StressedSnapshot extends StressScoreSnapshot {
  debt_servicing_ability: DebtServicingAbility;
  default_probability: DefaultProbability;
}

export interface StressTestResponse {
  base: StressScoreSnapshot;
  stressed: StressedSnapshot;
  scenario: string;
  scenario_params: Record<string, number>;
  scenario_label: string;
  key_insights: StressInsightItem[];
}

export type StressScenarioPayload = {
  scenario: 'revenue_down' | 'inflation_up';
  revenue_shock_pct?: number;
  rate_increase_bps?: number;
};

export async function runStressTest(
  entityId: number,
  payload: StressScenarioPayload
): Promise<StressTestResponse> {
  const res = await fetch(`${API_BASE}/api/analysis/${entityId}/stress`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const message = typeof data.detail === 'string' ? data.detail : data.detail?.message || res.statusText;
    throw new Error(message || 'Stress test failed');
  }
  return data as StressTestResponse;
}

export interface StressTestBatchResult {
  results: StressTestResponse[];
  cumulative?: StressTestResponse; // when 2+ scenarios: combined impact
}

export async function runStressTestBatch(
  entityId: number,
  scenarios: StressScenarioPayload[]
): Promise<StressTestBatchResult> {
  const res = await fetch(`${API_BASE}/api/analysis/${entityId}/stress/batch`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ scenarios }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const message = typeof data.detail === 'string' ? data.detail : data.detail?.message || res.statusText;
    throw new Error(message || 'Stress test failed');
  }
  return {
    results: (data.results ?? []) as StressTestResponse[],
    cumulative: data.cumulative as StressTestResponse | undefined,
  };
}

// Analysis
export const triggerResearch = (entityId: number) => fetchAPI(`/api/analysis/${entityId}/research`, { method: 'POST' });
export const getResearch = (entityId: number) => fetchAPI(`/api/analysis/${entityId}/research`);
export const crossVerify = (entityId: number) => fetchAPI(`/api/analysis/${entityId}/cross-verify`, { method: 'POST' });
export const computeScore = (entityId: number) => fetchAPI(`/api/analysis/${entityId}/score`, { method: 'POST' });
export const getScore = (entityId: number) => fetchAPI(`/api/analysis/${entityId}/score`);
export const generateSWOT = (entityId: number) => fetchAPI(`/api/analysis/${entityId}/swot`, { method: 'POST' });
export const getMockData = (entityId: number) => fetchAPI(`/api/analysis/${entityId}/mock-data`);

// Report
export const generateReport = (entityId: number) => fetchAPI(`/api/report/${entityId}/generate`, { method: 'POST' });
export const getReportPreview = (entityId: number) => fetchAPI(`/api/report/${entityId}/preview`);
export const downloadReport = async (entityId: number) => {
  const res = await fetch(`${API_BASE}/api/report/${entityId}/download`);
  if (!res.ok) throw new Error('Download failed');
  return res.blob();
};
