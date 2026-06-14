import axios, { AxiosError, AxiosInstance, InternalAxiosRequestConfig, AxiosResponse } from 'axios';
import type { ApiError } from '@/types';
import toast from 'react-hot-toast';

const BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

// Helper to safely extract error message from any API response shape
function extractErrorMessage(data: unknown): string {
  if (!data) return 'An unexpected error occurred';

  // Standard { detail: "string" } format
  if (typeof data === 'object' && 'detail' in data) {
    const detail = (data as Record<string, unknown>).detail;
    if (typeof detail === 'string') return detail;
    // FastAPI validation errors: detail is array of { type, loc, msg, input }
    if (Array.isArray(detail)) {
      return detail
        .filter((e): e is Record<string, unknown> => typeof e === 'object' && e !== null && 'msg' in e)
        .map((e) => e.msg as string)
        .join('; ');
    }
    if (typeof detail === 'object' && detail !== null) {
      return JSON.stringify(detail);
    }
  }

  // Generic error with message field
  if (typeof data === 'object' && 'message' in data) {
    return String((data as Record<string, unknown>).message);
  }

  return 'An unexpected error occurred';
}

export const apiClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  timeout: 300000, // 5 minutes for long operations like CTGAN training on large datasets
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - add session ID if available
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const sessionId = localStorage.getItem('syno_session_id');
    if (sessionId && config.headers) {
      config.headers['X-Session-ID'] = sessionId;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - handle errors globally
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    return response;
  },
  (error: AxiosError<ApiError>) => {
    const { response } = error;
    const message = response ? extractErrorMessage(response.data) : null;

    if (response) {
      const { status } = response;

      switch (status) {
        case 400:
          toast.error(message || 'Invalid request');
          break;
        case 401:
          toast.error('Session expired. Please refresh.');
          break;
        case 404:
          toast.error(message || 'Resource not found');
          break;
        case 409:
          toast.error(message || 'Conflict: Resource already exists');
          break;
        case 422:
          toast.error(message || 'Validation error');
          break;
        case 500:
          toast.error('Server error. Please try again later.');
          break;
        case 503:
          toast.error('Service unavailable. Backend may be down.');
          break;
        default:
          toast.error(message || 'An unexpected error occurred');
      }
    } else if (error.code === 'ECONNABORTED') {
      toast.error('Request timed out. Large datasets may take a few minutes. Please try again.');
    } else if (error.message === 'Network Error') {
      toast.error('Network error. Check your connection and backend.');
    }

    return Promise.reject(error);
  }
);

// Utility for uploading files with progress
export const uploadFile = async (
  file: File,
  onProgress?: (progress: number) => void
): Promise<unknown> => {
  const formData = new FormData();
  formData.append('files', file);

  const sessionId = localStorage.getItem('syno_session_id');

  if (!sessionId) {
    throw new Error('No active session. Please create a session first.');
  }

  const response = await axios.post(`${BASE_URL}/upload`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    params: {
      session_id: sessionId,
    },
    onUploadProgress: (event) => {
      if (event.total && onProgress) {
        const progress = Math.round((event.loaded * 100) / event.total);
        onProgress(progress);
      }
    },
  });

  return response.data;
};

export default apiClient;
