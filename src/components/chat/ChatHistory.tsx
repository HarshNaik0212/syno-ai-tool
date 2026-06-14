import React from 'react';
import { useVirtualizer } from '@tanstack/react-virtual';
import { cn } from '@/utils/cn';
import type { ChatMessage as ChatMessageType } from '@/types/chat';
import { ChatMessage } from './ChatMessage';
import { TypingIndicator } from './TypingIndicator';
import { format, isToday, isYesterday } from 'date-fns';
import { ArrowDown } from 'lucide-react';

interface ChatHistoryProps {
  messages: ChatMessageType[];
  isTyping: boolean;
  onScrollToTop?: () => void;
  hasMore?: boolean;
  onLoadMore?: () => void;
  className?: string;
  searchQuery?: string;
  filterType?: 'all' | 'operation' | 'conversation' | 'system';
}

export const ChatHistory: React.FC<ChatHistoryProps> = ({
  messages,
  isTyping,
  hasMore,
  onLoadMore,
  className,
  searchQuery,
  filterType = 'all',
}) => {
  const containerRef = React.useRef<HTMLDivElement>(null);
  const [autoScroll, setAutoScroll] = React.useState(true);
  const [showScrollButton, setShowScrollButton] = React.useState(false);

  // Filter messages
  const filteredMessages = React.useMemo(() => {
    let filtered = messages;

    // Filter by type
    if (filterType !== 'all') {
      filtered = filtered.filter((msg) => msg.type === filterType);
    }

    // Filter by search query
    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter((msg) =>
        msg.content.toLowerCase().includes(query)
      );
    }

    return filtered;
  }, [messages, filterType, searchQuery]);

  // Check if user is near bottom
  const handleScroll = () => {
    if (!containerRef.current) return;

    const { scrollTop, scrollHeight, clientHeight } = containerRef.current;
    const distanceFromBottom = scrollHeight - scrollTop - clientHeight;
    const isNearBottom = distanceFromBottom < 200;

    setAutoScroll(isNearBottom);
    setShowScrollButton(distanceFromBottom > 400);
  };

  // Auto-scroll when new messages arrive
  React.useEffect(() => {
    if (autoScroll && containerRef.current) {
      containerRef.current.scrollTo({
        top: containerRef.current.scrollHeight,
        behavior: 'smooth',
      });
    }
  }, [filteredMessages.length, autoScroll]);

  const scrollToBottom = () => {
    containerRef.current?.scrollTo({
      top: containerRef.current.scrollHeight,
      behavior: 'smooth',
    });
    setAutoScroll(true);
  };

  // Add date separators
  const messagesWithDates = React.useMemo(() => {
    const result: Array<ChatMessageType | { id: string; type: 'date_separator'; date: string; role: 'system' }> = [];
    let lastDate = '';

    filteredMessages.forEach((msg) => {
      const msgDate = new Date(msg.timestamp);
      let dateLabel = '';

      if (isToday(msgDate)) {
        dateLabel = 'Today';
      } else if (isYesterday(msgDate)) {
        dateLabel = 'Yesterday';
      } else {
        dateLabel = format(msgDate, 'MMMM d, yyyy');
      }

      if (dateLabel !== lastDate) {
        result.push({
          id: `date-${dateLabel}`,
          type: 'date_separator',
          date: dateLabel,
          role: 'system',
        } as any);
        lastDate = dateLabel;
      }

      result.push(msg);
    });

    return result;
  }, [filteredMessages]);

  return (
    <div className={cn('relative flex flex-col min-h-0', className)}>
      <div
        ref={containerRef}
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto px-4 py-4 space-y-4"
      >
        {messagesWithDates.length === 0 && !isTyping ? (
          <div className="min-h-full flex items-center justify-center">
            <div className="text-center py-12">
              <div className="text-4xl mb-3">💬</div>
              <h3 className="text-lg font-medium text-text-primary mb-2">
                Start a conversation
              </h3>
              <p className="text-sm text-text-secondary max-w-sm">
                Ask me to clean, format, generate synthetic data, or analyze your dataset.
                Or just ask me anything about data science!
              </p>
            </div>
          </div>
        ) : (
          <>
            {messagesWithDates.map((item, index) => {
              // Date separator
              if ((item as any).type === 'date_separator') {
                return (
                  <div key={(item as any).id} className="flex items-center gap-3 py-2">
                    <div className="flex-1 h-px bg-border" />
                    <span className="text-xs text-text-secondary font-medium">
                      {(item as any).date}
                    </span>
                    <div className="flex-1 h-px bg-border" />
                  </div>
                );
              }

              const message = item as ChatMessageType;
              return (
                <ChatMessage
                  key={message.id}
                  message={message}
                />
              );
            })}

            {isTyping && <TypingIndicator />}
          </>
        )}
      </div>

      {/* Scroll to bottom button */}
      {showScrollButton && (
        <button
          onClick={scrollToBottom}
          className="absolute bottom-4 right-4 p-2 rounded-full bg-surface border border-border shadow-lg hover:bg-[#252C33] transition-colors animate-fade-in"
        >
          <ArrowDown className="h-4 w-4 text-text-primary" />
        </button>
      )}
    </div>
  );
};
