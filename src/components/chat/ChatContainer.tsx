import React from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { cn } from '@/utils/cn';
import { ChatHistory } from './ChatHistory';
import { ChatInput } from './ChatInput';
import { ChatHistorySearch } from './ChatHistorySearch';
import { useChatStore } from '@/stores/chatStore';
import { useUIStore } from '@/stores/uiStore';
import { useDatasets } from '@/hooks/api';
import type { ChatContainerProps } from '@/types/chat';
import { Settings, Trash2, Download } from 'lucide-react';
import toast from 'react-hot-toast';

export const ChatContainer: React.FC<ChatContainerProps> = ({
  sessionId,
  hasDataset,
  className,
}) => {
  const {
    messages,
    isTyping,
    isLoading,
    searchQuery,
    filterType,
    setSearchQuery,
    setFilterType,
    sendMessage,
    uploadFile,
    retryMessage,
    editMessage,
    clearHistory,
    saveHistory,
    activeUploads,
  } = useChatStore();

  const queryClient = useQueryClient();
  const setDataPreviewOpen = useUIStore((s) => s.setDataPreviewOpen);
  const setActiveDataset = useUIStore((s) => s.setActiveDataset);

  const [showActions, setShowActions] = React.useState(false);

  // Fetch datasets from backend
  const { data: datasetsResponse } = useDatasets();

  // Check if any uploads are active
  const isUploading = activeUploads.size > 0;

  // Track previous upload count to detect completion
  const prevUploadCountRef = React.useRef(0);
  const prevMessageCountRef = React.useRef(0);

  // Detect when upload completes and open data preview
  React.useEffect(() => {
    const currentUploadCount = activeUploads.size;

    // Check if any uploads just completed
    if (prevUploadCountRef.current > 0 && currentUploadCount === 0) {
      console.log('Upload completed, invalidating datasets query');
      // Invalidate datasets query to fetch fresh data
      queryClient.invalidateQueries({ queryKey: ['datasets'] });
    }

    prevUploadCountRef.current = currentUploadCount;
  }, [activeUploads.size, queryClient]);

  // Update activeDataset when datasets response changes
  React.useEffect(() => {
    if (datasetsResponse?.datasets && datasetsResponse.datasets.length > 0) {
      const latestDataset = datasetsResponse.datasets[datasetsResponse.datasets.length - 1];
      console.log('Datasets response updated, setting active dataset:', latestDataset);
      setActiveDataset({
        id: latestDataset.id,
        name: latestDataset.name,
        rows: latestDataset.rows,
        columns: latestDataset.columns,
        format: latestDataset.format,
        size_bytes: 0,
        created_at: latestDataset.created_at,
        updated_at: latestDataset.created_at,
        is_active: true,
      });
    }
  }, [datasetsResponse, setActiveDataset]);

  // Update dataset info when operation results come in
  React.useEffect(() => {
    const messages = useChatStore.getState().messages;
    const currentMessageCount = messages.length;

    // Check if a new operation result message appeared
    if (currentMessageCount > prevMessageCountRef.current && currentMessageCount > 0) {
      const lastMessage = messages[messages.length - 1];
      
      // If it's an operation result, invalidate datasets to refresh
      if (lastMessage?.operation_result) {
        console.log('Operation completed, invalidating datasets query');
        queryClient.invalidateQueries({ queryKey: ['datasets'] });
        
        // The activeDataset will be updated by the datasets response effect above
        // Just open the preview if it's closed
        const isPreviewOpen = useUIStore.getState().dataPreviewOpen;
        if (!isPreviewOpen) {
          setTimeout(() => {
            setDataPreviewOpen(true);
          }, 500);
        }
      }
    }

    prevMessageCountRef.current = currentMessageCount;
  }, [messages.length, queryClient, setDataPreviewOpen]);

  // Filtered messages
  const filteredMessages = React.useMemo(() => {
    let filtered = messages;

    if (filterType !== 'all') {
      filtered = filtered.filter((msg) => msg.type === filterType);
    }

    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter((msg) =>
        msg.content.toLowerCase().includes(query)
      );
    }

    return filtered;
  }, [messages, filterType, searchQuery]);

  const handleSend = (content: string) => {
    if (!sessionId) return;
    sendMessage(content, sessionId, hasDataset);
  };

  const handleFileSelect = (file: File) => {
    if (!sessionId) return;
    uploadFile(file, sessionId);
  };

  const handleRetry = (messageId: string) => {
    if (!sessionId) return;
    retryMessage(messageId, sessionId, hasDataset);
  };

  const handleEdit = (messageId: string, newContent: string) => {
    if (!sessionId) return;
    editMessage(messageId, newContent, sessionId, hasDataset);
  };

  const handleClearHistory = () => {
    if (confirm('Are you sure you want to clear all chat history?')) {
      clearHistory();
      toast.success('Chat history cleared');
    }
  };

  const handleExportHistory = () => {
    const exportData = messages.map((msg) => ({
      role: msg.role,
      content: msg.content,
      timestamp: msg.timestamp,
      type: msg.type,
    }));

    const blob = new Blob([JSON.stringify(exportData, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `syno_chat_history_${sessionId}_${Date.now()}.json`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);

    toast.success('Chat history exported');
  };

  // Save history on changes
  React.useEffect(() => {
    if (sessionId && messages.length > 0) {
      saveHistory(sessionId);
    }
  }, [messages.length, sessionId]);

  return (
    <div
      className={cn(
        'flex flex-col flex-1 min-h-0 bg-surface/30',
        className
      )}
    >
      {/* Header with actions - FIXED at top */}
      <div className="flex-shrink-0 flex items-center justify-between px-4 py-2 border-b border-border bg-surface/50">
        <div className="flex items-center gap-2">
          <h2 className="text-sm font-semibold text-text-primary">Chat</h2>
          <span className="text-xs text-text-secondary">
            {filteredMessages.length} {filteredMessages.length === 1 ? 'message' : 'messages'}
          </span>
        </div>

        <div className="flex items-center gap-1">
          {/* Search */}
          <ChatHistorySearch
            query={searchQuery}
            onQueryChange={setSearchQuery}
            filterType={filterType}
            onFilterChange={setFilterType}
            onClear={() => {
              setSearchQuery('');
              setFilterType('all');
            }}
          />

          {/* Actions dropdown */}
          <div className="relative">
            <button
              onClick={() => setShowActions(!showActions)}
              className="p-1.5 rounded hover:bg-[#252C33] text-text-secondary hover:text-text-primary transition-colors"
            >
              <Settings className="h-4 w-4" />
            </button>

            {showActions && (
              <div className="absolute right-0 top-full mt-1 w-48 bg-[#161B22] border border-border rounded shadow-lg z-10">
                <button
                  onClick={handleExportHistory}
                  className="w-full flex items-center gap-2 px-3 py-2 text-sm text-text-primary hover:bg-[#1C2128] transition-colors"
                >
                  <Download className="h-3.5 w-3.5" />
                  Export History
                </button>
                <button
                  onClick={handleClearHistory}
                  className="w-full flex items-center gap-2 px-3 py-2 text-sm text-error hover:bg-error/10 transition-colors"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                  Clear History
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Chat history - SCROLLABLE area */}
      <ChatHistory
        messages={messages}
        isTyping={isTyping}
        searchQuery={searchQuery}
        filterType={filterType}
        className="flex-1 min-h-0"
      />

      {/* Chat input - FIXED at bottom */}
      <div className="flex-shrink-0">
        <ChatInput
          onSend={handleSend}
          onFileSelect={handleFileSelect}
          isLoading={isLoading}
          isUploading={isUploading}
          hasDataset={hasDataset}
          disabled={!sessionId}
        />
      </div>

      {/* Click outside to close actions */}
      {showActions && (
        <div
          className="fixed inset-0 z-0"
          onClick={() => setShowActions(false)}
        />
      )}
    </div>
  );
};
