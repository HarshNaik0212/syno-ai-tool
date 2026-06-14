import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { cn } from '@/utils/cn';
import { formatDistanceToNow } from 'date-fns';
import type { ChatMessage } from '@/types/chat';
import { MessageActions } from './MessageActions';
import { StatsCharts } from './StatsCharts';
import { Bot } from 'lucide-react';

interface AssistantMessageProps {
  message: ChatMessage;
  onRetry?: (id: string) => void;
  className?: string;
}

export const AssistantMessage: React.FC<AssistantMessageProps> = ({
  message,
  onRetry,
  className,
}) => {
  const isError = message.content?.startsWith('Error:') || message.content?.startsWith('ERROR:') || message.status === 'error';
  const [expanded, setExpanded] = React.useState(false);
  const contentRef = React.useRef<HTMLDivElement>(null);
  const [isLong, setIsLong] = React.useState(false);

  // Extract charts from operation_result metadata
  const charts = message.metadata?.charts || message.operation_result?.metadata?.charts;

  React.useEffect(() => {
    if (contentRef.current) {
      const lineHeight = parseInt(getComputedStyle(contentRef.current).lineHeight) || 20;
      const maxHeight = lineHeight * 15; // ~15 lines
      setIsLong(contentRef.current.scrollHeight > maxHeight);
    }
  }, [message.content]);

  return (
    <div className={cn('flex gap-2 group animate-fade-in', className)}>
      <div className="flex-shrink-0 mt-1">
        <div className="h-6 w-6 rounded bg-accent/20 flex items-center justify-center">
          <Bot className="h-3.5 w-3.5 text-accent" />
        </div>
      </div>
      <div className="flex-1 min-w-0 max-w-2xl">
        {isError ? (
          <div className="bg-error/5 border border-error/20 rounded px-3 py-2 text-sm text-error">
            <div className="flex items-start gap-2">
              <span className="font-medium">Error</span>
              <span className="flex-1">{message.content.replace(/^Error:?\s*/i, '')}</span>
            </div>
            {message.error && (
              <details className="mt-2 text-xs">
                <summary className="cursor-pointer text-error/70 hover:text-error">Show details</summary>
                <pre className="mt-1 p-2 bg-error/5 rounded font-mono text-error/80 overflow-x-auto">
                  {message.error}
                </pre>
              </details>
            )}
            {onRetry && message.role === 'user' && (
              <button
                onClick={() => onRetry(message.id)}
                className="mt-2 px-2 py-1 text-xs rounded bg-error/10 hover:bg-error/20 text-error transition-colors"
              >
                Retry
              </button>
            )}
          </div>
        ) : (
          <div className="space-y-3">
            {message.content && (
              <div className="relative">
                <div
                  ref={contentRef}
                  className={cn(
                    'text-sm text-text-primary leading-relaxed markdown-content',
                    !expanded && isLong && 'line-clamp-[15]'
                  )}
                >
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {message.content}
                  </ReactMarkdown>
                </div>

                {isLong && (
                  <button
                    onClick={() => setExpanded(!expanded)}
                    className="mt-1 text-xs text-accent hover:text-accent/80 transition-colors"
                  >
                    {expanded ? 'Show less' : 'Read more'}
                  </button>
                )}
              </div>
            )}

            {/* Show charts if available */}
            {charts && charts.length > 0 && (
              <StatsCharts charts={charts} />
            )}
          </div>
        )}
        
        <div className="flex items-center gap-2 mt-1">
          <span className="text-xs text-text-secondary">
            {formatDistanceToNow(new Date(message.timestamp), { addSuffix: true })}
          </span>
          <MessageActions
            message={message}
            onCopy={() => {}}
            onRetry={() => onRetry?.(message.id)}
            showRetry={message.status === 'error'}
          />
        </div>
      </div>
    </div>
  );
};
