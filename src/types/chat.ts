// Enhanced chat types for Syno AI chat management system

export type MessageType = 'operation' | 'conversation' | 'system';
export type UploadState = 'uploading' | 'processing' | 'completed' | 'failed';
export type MessageStatus = 'sending' | 'sent' | 'queued' | 'error' | 'success';

export interface OperationStats {
  rows: number;
  columns: number;
  size_mb: number;
}

export interface OperationResult {
  operation_type: string;
  summary: string;
  before_stats: OperationStats;
  after_stats: OperationStats;
  result_file_id?: string;
  parameters: Record<string, any>;
}

export interface UploadMetadata {
  uploadState: UploadState;
  progress: number; // 0-100
  filename: string;
  fileSize: number;
  uploadSpeed?: string; // "2.3 MB/s"
  rows?: number;
  columns?: number;
  error?: string;
}

export interface MessageMetadata {
  operationType?: string;
  datasetId?: string;
  resultFileId?: string;
  beforeStats?: OperationStats;
  afterStats?: OperationStats;
  upload?: UploadMetadata;
  [key: string]: any;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string; // ISO date string
  type: MessageType;
  status?: MessageStatus;
  metadata?: MessageMetadata;
  operation_result?: OperationResult;
  isEditing?: boolean;
  error?: string;
}

// Backend API types
export interface ChatRequest {
  session_id: string;
  message: string;
  message_type?: 'operation' | 'question';
  context?: {
    current_dataset_id?: string;
    recent_operations?: string[];
  };
}

export interface ChatResponse {
  response: string;
  type: 'operation' | 'conversation';
  intent?: string;
  confidence?: number;
  action?: string;
  operation_result?: {
    operation_type: string;
    summary: string;
    before_stats: { rows: number; columns: number; size_mb: number };
    after_stats: { rows: number; columns: number; size_mb: number };
    result_file_id?: string;
    parameters: Record<string, any>;
    metadata?: Record<string, any>;
  };
  metadata?: Record<string, any>;
  charts?: Array<{
    type: string;
    title: string;
    column?: string;
    image_base64: string;
  }>;
  chart_count?: number;
  summary?: any;
  new_dataset?: string;
  model_info?: any;
  stats?: any;
}

export interface ChatHistoryResponse {
  messages: Array<{
    role: 'user' | 'assistant';
    content: string;
    timestamp: string;
    type?: MessageType;
    metadata?: MessageMetadata;
    operation_result?: OperationResult;
  }>;
  total: number;
  has_more: boolean;
}

export interface UploadResponse {
  message: string;
  files: Array<{
    file_id: string;
    original_name: string;
    file_path: string;
    format: string;
    rows: number;
    columns: number;
    size_bytes: number;
    column_names: string[];
  }>;
  current_dataset: string;
}

// Chat store state
export interface ChatState {
  messages: ChatMessage[];
  isExpanded: boolean;
  isTyping: boolean;
  isLoading: boolean;
  error: string | null;
  
  // Upload tracking
  activeUploads: Map<string, UploadMetadata>;
  
  // Message queue for concurrent operations
  messageQueue: Array<{
    id: string;
    content: string;
    timestamp: string;
  }>;
  
  // Pagination for history
  historyLoaded: boolean;
  historyOffset: number;
  hasMoreHistory: boolean;
  
  // Search and filter
  searchQuery: string;
  filterType: MessageType | 'all';
}

// Upload progress tracking
export interface UploadProgressEvent {
  loaded: number;
  total: number;
  bytesPerSecond: number;
  percentage: number;
}

// Component prop types
export interface ChatContainerProps {
  sessionId: string | null;
  hasDataset: boolean;
  className?: string;
}

export interface ChatHistoryProps {
  messages: ChatMessage[];
  isTyping: boolean;
  onScrollToTop?: () => void;
  hasMore?: boolean;
  onLoadMore?: () => void;
  className?: string;
}

export interface ChatMessageProps {
  message: ChatMessage;
  onEdit?: (id: string, newContent: string) => void;
  onRetry?: (id: string) => void;
  onDelete?: (id: string) => void;
}

export interface ChatInputProps {
  onSend: (message: string) => void;
  onFileSelect?: (file: File) => void;
  isLoading: boolean;
  isUploading: boolean;
  hasDataset: boolean;
  disabled?: boolean;
  className?: string;
}

export interface TypingIndicatorProps {
  text?: string;
  className?: string;
}

export interface OperationResultCardProps {
  result: OperationResult;
  onDownload?: (fileId: string) => void;
  onViewDetails?: () => void;
  className?: string;
}

export interface UploadProgressMessageProps {
  metadata: UploadMetadata;
  messageId: string;
  onComplete?: () => void;
}

export interface MessageActionsProps {
  message: ChatMessage;
  onCopy: () => void;
  onRetry?: () => void;
  onEdit?: () => void;
  showCopy?: boolean;
  showRetry?: boolean;
  showEdit?: boolean;
}

export interface ChatHistorySearchProps {
  query: string;
  onQueryChange: (query: string) => void;
  filterType: MessageType | 'all';
  onFilterChange: (filter: MessageType | 'all') => void;
  onClear: () => void;
  className?: string;
}
