import { create } from 'zustand';
import axios from 'axios';
import type {
  ChatMessage,
  ChatState,
  ChatResponse,
  ChatHistoryResponse,
  UploadResponse,
  UploadMetadata,
  MessageMetadata,
  OperationResult,
  UploadProgressEvent,
} from '@/types/chat';
import apiClient from '@/api/client';
import toast from 'react-hot-toast';

// Helper functions
const generateId = () => `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;

const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
};

const calculateUploadSpeed = (loaded: number, startTime: number): string => {
  const elapsed = (Date.now() - startTime) / 1000; // seconds
  if (elapsed === 0) return '0 B/s';
  const bytesPerSecond = loaded / elapsed;
  return formatFileSize(bytesPerSecond) + '/s';
};

const CHAT_HISTORY_KEY = (sessionId: string) => `syno_chat_history_${sessionId}`;

interface ChatStore extends ChatState {
  // Core actions
  addMessage: (message: Omit<ChatMessage, 'id' | 'timestamp'>) => string; // returns message id
  updateMessage: (id: string, updates: Partial<ChatMessage>) => void;
  removeMessage: (id: string) => void;
  clearHistory: () => void;
  loadHistory: (sessionId: string) => Promise<void>;
  saveHistory: (sessionId: string) => void;

  // UI state
  setExpanded: (expanded: boolean) => void;
  setTyping: (typing: boolean) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;

  // Upload tracking
  addUpload: (messageId: string, metadata: UploadMetadata) => void;
  updateUpload: (messageId: string, updates: Partial<UploadMetadata>) => void;
  removeUpload: (messageId: string) => void;

  // Message queue
  queueMessage: (content: string) => void;
  processQueue: () => void;
  clearQueue: () => void;

  // Search and filter
  setSearchQuery: (query: string) => void;
  setFilterType: (filter: ChatState['filterType']) => void;

  // Core operations
  sendMessage: (content: string, sessionId: string, hasDataset: boolean) => Promise<void>;
  uploadFile: (file: File, sessionId: string) => Promise<void>;
  retryMessage: (messageId: string, sessionId: string, hasDataset: boolean) => Promise<void>;
  editMessage: (messageId: string, newContent: string, sessionId: string, hasDataset: boolean) => Promise<void>;
}

const initialState: ChatState = {
  messages: [],
  isExpanded: false,
  isTyping: false,
  isLoading: false,
  error: null,
  activeUploads: new Map(),
  messageQueue: [],
  historyLoaded: false,
  historyOffset: 0,
  hasMoreHistory: false,
  searchQuery: '',
  filterType: 'all',
};

export const useChatStore = create<ChatStore>()((set, get) => ({
  ...initialState,

  // Add a new message and return its ID
  addMessage: (message) => {
    const id = generateId();
    const newMessage: ChatMessage = {
      id,
      role: message.role,
      content: message.content,
      timestamp: new Date().toISOString(),
      type: message.type,
      status: message.status || 'sent',
      metadata: message.metadata,
      operation_result: message.operation_result,
    };

    set((state) => ({
      messages: [...state.messages, newMessage],
      isExpanded: true, // Auto-expand on new message
    }));

    return id;
  },

  updateMessage: (id, updates) => {
    set((state) => ({
      messages: state.messages.map((msg) =>
        msg.id === id ? { ...msg, ...updates } : msg
      ),
    }));
  },

  removeMessage: (id) => {
    set((state) => ({
      messages: state.messages.filter((msg) => msg.id !== id),
    }));
  },

  clearHistory: () => {
    set({ messages: [], historyLoaded: false, historyOffset: 0, hasMoreHistory: false });
    const sessionId = localStorage.getItem('syno_session_id');
    if (sessionId) {
      localStorage.removeItem(CHAT_HISTORY_KEY(sessionId));
      // Also clear on backend
      apiClient.post('/chat/history/clear', null, {
        params: { session_id: sessionId },
      }).catch(() => {});
    }
  },

  loadHistory: async (sessionId: string) => {
    // Try loading from localStorage first
    const stored = localStorage.getItem(CHAT_HISTORY_KEY(sessionId));
    if (stored) {
      try {
        const messages = JSON.parse(stored) as ChatMessage[];
        set({
          messages,
          historyLoaded: true,
          isExpanded: messages.length > 3,
        });
        return;
      } catch {
        localStorage.removeItem(CHAT_HISTORY_KEY(sessionId));
      }
    }

    // Fallback: load from backend
    try {
      const response = await apiClient.get<ChatHistoryResponse>('/chat/history', {
        params: { session_id: sessionId, limit: 100, offset: 0 },
      });

      const messages: ChatMessage[] = response.data.messages.map((msg) => ({
        id: generateId(),
        role: msg.role,
        content: msg.content,
        timestamp: msg.timestamp,
        type: msg.type || 'conversation',
        metadata: msg.metadata,
        operation_result: msg.operation_result,
      }));

      set({
        messages,
        historyLoaded: true,
        historyOffset: 100,
        hasMoreHistory: response.data.has_more,
        isExpanded: messages.length > 3,
      });

      // Save to localStorage
      localStorage.setItem(CHAT_HISTORY_KEY(sessionId), JSON.stringify(messages));
    } catch (error) {
      console.error('Failed to load chat history:', error);
    }
  },

  saveHistory: (sessionId: string) => {
    const { messages } = get();
    localStorage.setItem(CHAT_HISTORY_KEY(sessionId), JSON.stringify(messages));
  },

  setExpanded: (expanded) => set({ isExpanded: expanded }),
  setTyping: (typing) => set({ isTyping: typing }),
  setLoading: (loading) => set({ isLoading: loading }),
  setError: (error) => set({ error }),

  // Upload tracking
  addUpload: (messageId, metadata) => {
    set((state) => {
      const newUploads = new Map(state.activeUploads);
      newUploads.set(messageId, metadata);
      return { activeUploads: newUploads };
    });
  },

  updateUpload: (messageId, updates) => {
    set((state) => {
      const newUploads = new Map(state.activeUploads);
      const existing = newUploads.get(messageId);
      if (existing) {
        newUploads.set(messageId, { ...existing, ...updates });
      }
      return { activeUploads: newUploads };
    });
  },

  removeUpload: (messageId) => {
    set((state) => {
      const newUploads = new Map(state.activeUploads);
      newUploads.delete(messageId);
      return { activeUploads: newUploads };
    });
  },

  // Message queue
  queueMessage: (content) => {
    set((state) => ({
      messageQueue: [
        ...state.messageQueue,
        { id: generateId(), content, timestamp: new Date().toISOString() },
      ],
    }));
  },

  processQueue: () => {
    const { messageQueue } = get();
    if (messageQueue.length > 0 && !get().isLoading) {
      const [next, ...rest] = messageQueue;
      set({ messageQueue: rest });
      // Note: This will be handled by the component to actually send the message
    }
  },

  clearQueue: () => set({ messageQueue: [] }),

  setSearchQuery: (query) => set({ searchQuery: query }),
  setFilterType: (filterType) => set({ filterType }),

  // Send a message to the backend
  sendMessage: async (content, sessionId, hasDataset) => {
    const { addMessage, updateMessage, setTyping, setLoading, setError, saveHistory } = get();

    // Add user message
    const userMsgId = addMessage({
      role: 'user',
      content,
      type: hasDataset ? 'operation' : 'conversation',
      status: 'sent',
    });

    // Add a temporary "training" message for long operations
    const lowerContent = content.toLowerCase();
    const isLongOperation = lowerContent.includes('synthetic') || lowerContent.includes('generate') || lowerContent.includes('ctgan') || lowerContent.includes('tvae');
    
    let progressMsgId: string | null = null;
    if (isLongOperation && hasDataset) {
      progressMsgId = addMessage({
        role: 'system',
        content: '🤖 Training CTGAN model on your dataset... This may take a minute for large datasets.',
        type: 'system',
        status: 'sending',
      });
    }

    setTyping(true);
    setLoading(true);

    try {
      const response = await apiClient.post<ChatResponse>('/chat',
        { message: content },
        { params: { session_id: sessionId } }
      );

      // Remove progress message if it exists
      if (progressMsgId) {
        updateMessage(progressMsgId, {
          content: '✅ Model training complete!',
          status: 'success',
        });
        // Hide it after a moment
        setTimeout(() => {
          get().removeMessage(progressMsgId!);
        }, 2000);
      }

      setTyping(false);

      // Determine message type
      const isOperation = response.data.type === 'operation' || response.data.operation_result;

      // Build operation result if present
      let operationResult: OperationResult | undefined;
      if (response.data.operation_result) {
        const opResult = response.data.operation_result;
        operationResult = {
          operation_type: opResult.operation_type,
          summary: opResult.summary,
          before_stats: opResult.before_stats,
          after_stats: opResult.after_stats,
          result_file_id: opResult.result_file_id,
          parameters: opResult.parameters,
        };
      }

      // Extract charts from response if available
      const charts = response.data.charts || [];

      // Add assistant message
      addMessage({
        role: 'assistant',
        content: response.data.response,
        type: isOperation ? 'operation' : 'conversation',
        status: 'success',
        operation_result: operationResult,
        metadata: operationResult ? {
          operationType: operationResult.operation_type,
          resultFileId: operationResult.result_file_id,
          beforeStats: operationResult.before_stats,
          afterStats: operationResult.after_stats,
          charts: charts.length > 0 ? charts : undefined,
        } : undefined,
      });

      // Save to localStorage
      saveHistory(sessionId);

      // Process next message in queue if any
      get().processQueue();
    } catch (error: any) {
      setTyping(false);
      setLoading(false);

      updateMessage(userMsgId, { status: 'error' });

      const errorMessage = error?.response?.data?.detail || error?.message || 'Failed to send message';
      setError(errorMessage);

      addMessage({
        role: 'assistant',
        content: `Error: ${errorMessage}`,
        type: 'system',
        status: 'error',
        error: errorMessage,
      });

      toast.error('Failed to send message');
    } finally {
      setLoading(false);
    }
  },

  // Upload a file with progress tracking
  uploadFile: async (file, sessionId) => {
    const { addMessage, updateMessage, addUpload, updateUpload, removeUpload, saveHistory } = get();

    const uploadStartTime = Date.now();

    // Create upload progress message
    const uploadMsgId = addMessage({
      role: 'system',
      content: `Uploading ${file.name}...`,
      type: 'system',
      status: 'sending',
      metadata: {
        upload: {
          uploadState: 'uploading',
          progress: 0,
          filename: file.name,
          fileSize: file.size,
        },
      },
    });

    addUpload(uploadMsgId, {
      uploadState: 'uploading',
      progress: 0,
      filename: file.name,
      fileSize: file.size,
    });

    const formData = new FormData();
    formData.append('files', file);

    try {
      const response = await axios.post<UploadResponse>(
        `${import.meta.env.VITE_API_URL || '/api/v1'}/upload`,
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
          params: { session_id: sessionId },
          onUploadProgress: (progressEvent) => {
            const total = progressEvent.total || 1;
            const percentCompleted = Math.round(
              (progressEvent.loaded * 100) / total
            );
            const speed = calculateUploadSpeed(progressEvent.loaded, uploadStartTime);

            updateMessage(uploadMsgId, {
              content: `Uploading ${file.name}... ${percentCompleted}%`,
              metadata: {
                upload: {
                  uploadState: 'uploading',
                  progress: percentCompleted,
                  filename: file.name,
                  fileSize: file.size,
                  uploadSpeed: speed,
                },
              },
            });

            updateUpload(uploadMsgId, {
              progress: percentCompleted,
              uploadSpeed: speed,
            });
          },
        }
      );

      // Upload completed
      const fileData = response.data.files[0];
      updateMessage(uploadMsgId, {
        content: `✓ Uploaded ${fileData.original_name} (${formatFileSize(fileData.size_bytes)}, ${fileData.rows.toLocaleString()} rows, ${fileData.columns} columns)`,
        type: 'system',
        status: 'success',
        metadata: {
          upload: {
            uploadState: 'completed',
            progress: 100,
            filename: fileData.original_name,
            fileSize: fileData.size_bytes,
            rows: fileData.rows,
            columns: fileData.columns,
          },
        },
      });

      updateUpload(uploadMsgId, {
        uploadState: 'completed',
        progress: 100,
        rows: fileData.rows,
        columns: fileData.columns,
      });

      // Remove from active uploads after a delay
      setTimeout(() => removeUpload(uploadMsgId), 2000);

      // Save to localStorage
      saveHistory(sessionId);

      // Process queued messages
      get().processQueue();

      toast.success(`Uploaded ${fileData.original_name}`);
    } catch (error: any) {
      const errorMessage = error?.response?.data?.detail || error?.message || 'Upload failed';

      updateMessage(uploadMsgId, {
        content: `✗ Upload failed: ${file.name}`,
        type: 'system',
        status: 'error',
        error: errorMessage,
        metadata: {
          upload: {
            uploadState: 'failed',
            progress: 0,
            filename: file.name,
            fileSize: file.size,
            error: errorMessage,
          },
        },
      });

      updateUpload(uploadMsgId, {
        uploadState: 'failed',
        progress: 0,
        error: errorMessage,
      });

      setTimeout(() => removeUpload(uploadMsgId), 5000);

      toast.error(`Upload failed: ${errorMessage}`);
    }
  },

  // Retry a failed message
  retryMessage: async (messageId, sessionId, hasDataset) => {
    const { messages, updateMessage, sendMessage } = get();
    const message = messages.find((m) => m.id === messageId);

    if (!message || message.role !== 'user') return;

    updateMessage(messageId, { status: 'sending', error: undefined });
    await sendMessage(message.content, sessionId, hasDataset);
  },

  // Edit and resend a message
  editMessage: async (messageId, newContent, sessionId, hasDataset) => {
    const { updateMessage, sendMessage } = get();

    updateMessage(messageId, { isEditing: false });
    await sendMessage(newContent, sessionId, hasDataset);
  },
}));
