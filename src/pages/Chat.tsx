import React, { useEffect } from 'react';
import { useUIStore } from '@/stores/uiStore';
import { useSessionStore } from '@/stores/sessionStore';
import { useChatStore } from '@/stores/chatStore';
import { useCreateSession } from '@/hooks/api';
import { ChatContainer } from '@/components/chat/ChatContainer';
import { DataPreview } from '@/components/data/DataPreview';
import { ChevronUp, ChevronDown, MessageSquare } from 'lucide-react';

export const ChatPage: React.FC = () => {
  const session = useSessionStore((s) => s.session);
  const dataPreviewOpen = useUIStore((s) => s.dataPreviewOpen);
  const toggleDataPreview = useUIStore((s) => s.toggleDataPreview);
  const activeDataset = useUIStore((s) => s.activeDataset);
  const loadHistory = useChatStore((s) => s.loadHistory);

  const createSession = useCreateSession();

  // Load chat history when session is available (don't auto-create session)
  useEffect(() => {
    if (session?.id) {
      loadHistory(session.id);
    }
  }, [session?.id]);

  // Wait for session before allowing chat
  const hasDataset = !!session?.active_dataset_id || !!activeDataset;

  // Show empty chat UI even without session (don't blank out)
  if (!session) {
    return (
      <div className="flex-1 min-h-0 flex flex-col items-center justify-center relative bg-surface">
        <div className="text-center space-y-4 max-w-md px-6">
          <div className="h-16 w-16 rounded-full bg-accent/10 flex items-center justify-center mx-auto">
            <MessageSquare className="h-8 w-8 text-accent" />
          </div>
          <h2 className="text-xl font-semibold text-text-primary">Welcome to Syno AI</h2>
          <p className="text-sm text-text-secondary">
            Start a new chat to upload data, clean datasets, generate insights, or ask anything about your data.
          </p>
          <button
            onClick={() => createSession.mutate({})}
            disabled={createSession.isPending}
            className="px-4 py-2 bg-accent hover:bg-accent-hover text-white rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
          >
            {createSession.isPending ? 'Starting...' : 'Start New Chat'}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 min-h-0 flex flex-col relative">
      {/* Main chat container */}
      <ChatContainer
        sessionId={session.id}
        hasDataset={hasDataset}
      />

      {/* Data preview panel with smooth slide animation */}
      <div
        className={`absolute bottom-0 left-0 right-0 bg-surface border-t border-border shadow-2xl z-20 transition-all duration-300 ease-in-out overflow-hidden ${
          dataPreviewOpen ? 'h-96 translate-y-0' : 'h-0 translate-y-full border-0'
        }`}
      >
        <div className="relative h-full">
          <DataPreview className="h-full" />
        </div>
      </div>

      {/* Toggle button - positioned at the edge of the panel when open */}
      {dataPreviewOpen && (
        <button
          onClick={toggleDataPreview}
          className="absolute bottom-96 right-4 z-30 bg-surface border border-border rounded-t-lg px-3 py-2 shadow-lg hover:bg-background transition-all duration-200 group"
          aria-label="Collapse data preview"
          title="Collapse preview"
        >
          <div className="flex items-center gap-1.5">
            <ChevronDown className="h-4 w-4 text-text-secondary group-hover:text-text-primary transition-colors" />
            <span className="text-xs text-text-secondary group-hover:text-text-primary transition-colors">
              Close
            </span>
          </div>
        </button>
      )}

      {/* Show button to open preview when closed (only if dataset exists) */}
      {!dataPreviewOpen && hasDataset && (
        <button
          onClick={toggleDataPreview}
          className="absolute bottom-0 right-4 z-30 bg-surface border border-border border-b-0 rounded-t-lg px-3 py-2 shadow-lg hover:bg-background transition-all duration-200 group animate-pulse-slow"
          aria-label="Open data preview"
          title="Expand to preview data"
        >
          <div className="flex items-center gap-1.5">
            <ChevronUp className="h-4 w-4 text-accent group-hover:text-text-primary transition-colors" />
            <span className="text-xs text-text-secondary group-hover:text-text-primary transition-colors font-medium">
              Preview Data
            </span>
          </div>
        </button>
      )}
    </div>
  );
};
