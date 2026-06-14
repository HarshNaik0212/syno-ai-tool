// Core types for Syno AI platform

export * from './chat';

export type DatasetFormat = 'csv' | 'parquet' | 'excel';
export type OperationType = 
  | 'clean_data'
  | 'generate_synthetic'
  | 'show_stats'
  | 'export'
  | 'remove_nulls'
  | 'deduplicate'
  | 'normalize'
  | 'encode_categoricals'
  | 'impute_missing'
  | 'custom';

export type OperationStatus = 'pending' | 'running' | 'completed' | 'failed' | 'undone';
export type ModelType = 'CTGAN' | 'TVAE' | 'GaussianCopula' | 'CopulaGAN';
export type ColumnType = 'string' | 'number' | 'boolean' | 'datetime' | 'category' | 'object';

// Session
export interface Session {
  id: string;
  active_dataset_id: string | null;
  created_at: string;
  updated_at: string;
  status: 'active' | 'inactive' | 'error';
}

export interface SessionCreateRequest {
  name?: string;
}

// Backend returns session_id + created_at directly (not wrapped)
export interface SessionCreateResponse {
  session_id: string;
  created_at: string;
  message: string;
}

export interface SessionResponse {
  session_id: string;
  is_active: boolean;
  created_at: string;
  datasets: Array<{
    id: string;
    name: string;
    rows: number;
    columns: number;
    is_synthetic: boolean;
  }>;
  session_data: Record<string, unknown>;
}

// Dataset
export interface Dataset {
  id: string;
  name: string;
  format: DatasetFormat;
  rows: number;
  columns: number;
  size_bytes: number;
  created_at: string;
  updated_at: string;
  is_active: boolean;
  schema?: ColumnSchema[];
  quality_score?: number;
  missing_values?: number;
  duplicates?: number;
  memory_usage?: number;
}

export interface ColumnSchema {
  name: string;
  type: ColumnType;
  nullable: boolean;
  unique_count?: number;
  missing_count?: number;
}

export interface DatasetListResponse {
  datasets: Dataset[];
  total: number;
}

// Operation
export interface Operation {
  id: string;
  type: OperationType;
  status: OperationStatus;
  input_dataset_id: string | null;
  output_dataset_id: string | null;
  parameters: Record<string, unknown>;
  created_at: string;
  completed_at: string | null;
  error_message: string | null;
  duration_ms: number | null;
  before_stats: OperationStats | null;
  after_stats: OperationStats | null;
}

export interface OperationStats {
  rows: number;
  columns: number;
  memory_bytes: number;
  missing_values: number;
  duplicates: number;
}

export interface OperationListResponse {
  operations: Operation[];
  total: number;
}

// Chat
export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  operation?: Operation;
  operation_result?: OperationResult;
  is_loading?: boolean;
}

export interface OperationResult {
  operation_type: OperationType;
  before: OperationStats;
  after: OperationStats;
  dataset_id: string;
  download_url?: string;
}

export interface ChatRequest {
  message: string;
  dataset_id?: string;
  operation_type?: OperationType;
}

export interface ChatResponse {
  message: string;
  operation?: Operation;
  operation_result?: OperationResult;
}

// Model
export interface Model {
  id: string;
  name: string;
  type: ModelType;
  dataset_id: string;
  created_at: string;
  metrics: ModelMetrics;
  config: Record<string, unknown>;
  is_active: boolean;
  status: 'training' | 'ready' | 'failed';
}

export interface ModelMetrics {
  quality_score?: number;
  column_correlation?: number;
  category_coverage?: number;
  boundary_adherence?: number;
  training_time_ms?: number;
  epochs?: number;
}

export interface ModelListResponse {
  models: Model[];
  total: number;
}

// File Upload
export interface UploadResponse {
  dataset: Dataset;
  message: string;
}

// Data Profile
export interface DataProfile {
  dataset_id: string;
  columns: ColumnProfile[];
  row_count: number;
  memory_usage: number;
  quality_score: number;
  missing_values_total: number;
  duplicates_count: number;
}

export interface ColumnProfile {
  name: string;
  type: ColumnType;
  missing_count: number;
  unique_count: number;
  mean?: number;
  std?: number;
  min?: string;
  max?: string;
  distribution?: Record<string, number>;
}

// Compare
export interface CompareRequest {
  real_dataset_id: string;
  synthetic_dataset_id: string;
}

export interface CompareResponse {
  column_correlations: Record<string, number>;
  distribution_similarity: Record<string, number>;
  overall_score: number;
}

// Health
export interface HealthStatus {
  status: 'healthy' | 'degraded' | 'unhealthy';
  version: string;
  uptime_seconds: number;
  services: Record<string, string>;
}

// Undo
export interface UndoResponse {
  success: boolean;
  message: string;
  previous_operation: Operation | null;
}

// Export
export interface ExportRequest {
  dataset_id: string;
  format: 'csv' | 'parquet' | 'excel';
}

export interface ExportResponse {
  file_id: string;
  download_url: string;
  format: string;
  size_bytes: number;
}

// API Error
export interface ApiError {
  detail: string;
  status_code: number;
  error_type?: string;
}

// Pagination
export interface PaginationParams {
  page?: number;
  limit?: number;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}
