import apiClient from './client';
import type {
  Session,
  SessionResponse,
  SessionCreateRequest,
  SessionCreateResponse,
  Dataset,
  DatasetListResponse,
  Operation,
  OperationListResponse,
  ChatRequest,
  ChatResponse,
  ChatHistoryResponse,
  Model,
  ModelListResponse,
  DataProfile,
  CompareRequest,
  CompareResponse,
  HealthStatus,
  UndoResponse,
  ExportRequest,
  ExportResponse,
  UploadResponse,
  PaginationParams,
} from '@/types';

// Helper to get session ID from localStorage
function getSessionId(): string | null {
  return localStorage.getItem('syno_session_id');
}

// Session endpoints
export const sessionApi = {
  list: () =>
    apiClient.get('/sessions').then((r) => r.data),

  create: (data?: SessionCreateRequest) =>
    apiClient.post<SessionCreateResponse>('/session/create', data).then((r) => r.data),

  get: (id: string) =>
    apiClient.get<SessionResponse>(`/session/${id}`).then((r) => r.data),

  delete: (id: string) =>
    apiClient.delete(`/sessions/${id}`).then((r) => r.data),

  switchSession: (id: string) => {
    localStorage.setItem('syno_session_id', id);
  },
};

// Dataset endpoints
export const datasetApi = {
  list: (params?: PaginationParams) => {
    const sessionId = getSessionId();
    return apiClient
      .get<DatasetListResponse>('/datasets', {
        params: { session_id: sessionId, ...params },
      })
      .then((r) => r.data);
  },

  get: (id: string) =>
    apiClient.get<Dataset>(`/datasets/${id}`).then((r) => r.data),

  setActive: (id: string) => {
    const sessionId = getSessionId();
    return apiClient
      .post<Dataset>(`/datasets/${id}/set-active`, null, {
        params: { session_id: sessionId },
      })
      .then((r) => r.data);
  },

  delete: (id: string) =>
    apiClient.delete(`/datasets/${id}`).then((r) => r.data),

  download: (id: string) =>
    apiClient.get(`/datasets/${id}/download`, { responseType: 'blob' }).then((r) => r.data),

  getProfile: (id: string) =>
    apiClient.get<DataProfile>(`/datasets/${id}/profile`).then((r) => r.data),

  getData: (id: string, limit = 100, offset = 0) => {
    const sessionId = getSessionId();
    return apiClient
      .get(`/datasets/${id}/data`, {
        params: { session_id: sessionId, limit, offset },
      })
      .then((r) => r.data);
  },

  listAll: () =>
    apiClient.get('/datasets/all').then((r) => r.data),
};

// Operation endpoints
export const operationApi = {
  list: (params?: PaginationParams) => {
    const sessionId = getSessionId();
    return apiClient
      .get<OperationListResponse>('/operations', {
        params: { session_id: sessionId, ...params },
      })
      .then((r) => r.data);
  },

  listAll: (params?: PaginationParams) => {
    return apiClient
      .get<OperationListResponse>('/operations/all', { params })
      .then((r) => r.data);
  },

  get: (id: string) =>
    apiClient.get<Operation>(`/operations/${id}`).then((r) => r.data),

  undo: () => {
    const sessionId = getSessionId();
    return apiClient
      .post<UndoResponse>('/undo', null, {
        params: { session_id: sessionId },
      })
      .then((r) => r.data);
  },

  export: (data: ExportRequest) => {
    const sessionId = getSessionId();
    return apiClient
      .post<ExportResponse>('/export', data, {
        params: { session_id: sessionId },
      })
      .then((r) => r.data);
  },
};

// Chat endpoints
export const chatApi = {
  send: (data: ChatRequest) => {
    const sessionId = getSessionId();
    return apiClient
      .post<ChatResponse>('/chat', { message: data.message }, {
        params: { session_id: sessionId },
      })
      .then((r) => r.data);
  },
  
  getHistory: (limit = 100, offset = 0) => {
    const sessionId = getSessionId();
    return apiClient
      .get<ChatHistoryResponse>('/chat/history', {
        params: { session_id: sessionId, limit, offset },
      })
      .then((r) => r.data);
  },
  
  clearHistory: () => {
    const sessionId = getSessionId();
    return apiClient
      .post('/chat/history/clear', null, {
        params: { session_id: sessionId },
      })
      .then((r) => r.data);
  },
};

// Model endpoints
export const modelApi = {
  list: (params?: PaginationParams) =>
    apiClient.get<ModelListResponse>('/models', { params }).then((r) => r.data),
  
  get: (id: string) =>
    apiClient.get<Model>(`/models/${id}`).then((r) => r.data),
  
  create: (data: Record<string, unknown>) =>
    apiClient.post<Model>('/models', data).then((r) => r.data),
  
  delete: (id: string) =>
    apiClient.delete(`/models/${id}`).then((r) => r.data),
};

// Compare endpoints
export const compareApi = {
  compare: (data: CompareRequest) =>
    apiClient.post<CompareResponse>('/compare', data).then((r) => r.data),
};

// Health endpoint
export const healthApi = {
  check: () =>
    apiClient.get<HealthStatus>('/health', { baseURL: import.meta.env.VITE_API_URL?.replace('/api/v1', '') || '' }).then((r) => r.data),
};

// Upload (already defined in client.ts, re-export for convenience)
export { uploadFile } from './client';
