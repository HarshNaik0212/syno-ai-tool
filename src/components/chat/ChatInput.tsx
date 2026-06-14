import React from 'react';
import { Button } from '@/components/common/Button';
import { cn } from '@/utils/cn';
import { Send, Paperclip, X, Loader2 } from 'lucide-react';

interface ChatInputProps {
  onSend: (message: string) => void;
  onFileSelect?: (file: File) => void;
  isLoading: boolean;
  isUploading: boolean;
  hasDataset: boolean;
  disabled?: boolean;
  className?: string;
}

const quickActions = [
  { label: '🧹 Clean Data', value: 'Clean this dataset and fix any issues' },
  { label: '📊 Show Stats', value: 'Show me statistics for this dataset' },
  { label: '🎲 Generate Synthetic', value: 'Generate 1000 synthetic rows' },
  { label: '💾 Export', value: 'Export the current dataset as CSV' },
];

export const ChatInput: React.FC<ChatInputProps> = ({
  onSend,
  onFileSelect,
  isLoading,
  isUploading,
  hasDataset,
  disabled = false,
  className,
}) => {
  const [input, setInput] = React.useState('');
  const textareaRef = React.useRef<HTMLTextAreaElement>(null);
  const fileInputRef = React.useRef<HTMLInputElement>(null);

  const placeholder = hasDataset
    ? 'Ask me to clean, format, generate synthetic data, or ask any question...'
    : 'Upload a dataset to get started, or ask me anything about data science...';

  const handleSend = () => {
    if (!input.trim() || isLoading || isUploading || disabled) return;
    onSend(input.trim());
    setInput('');
    // Reset textarea height
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
    // Cmd/Ctrl+K to clear input
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
      e.preventDefault();
      setInput('');
      if (textareaRef.current) {
        textareaRef.current.focus();
      }
    }
  };

  const handleTextareaChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value);
    // Auto-resize textarea (max 5 lines ~120px)
    const textarea = e.target;
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
  };

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && onFileSelect) {
      onFileSelect(file);
      // Reset input so same file can be selected again
      e.target.value = '';
    }
  };

  const handleAttachClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className={cn('border-t border-border bg-surface/50 p-3', className)}>
      {/* Quick actions */}
      {hasDataset && (
        <div className="flex gap-1.5 mb-3 overflow-x-auto pb-1">
          {quickActions.map((action) => (
            <button
              key={action.label}
              onClick={() => onSend(action.value)}
              disabled={isLoading || isUploading || disabled}
              className="flex-shrink-0 px-2.5 py-1 text-xs rounded-full bg-[#1C2128] text-text-secondary hover:text-text-primary hover:bg-[#252C33] transition-colors disabled:opacity-50 disabled:cursor-not-allowed border border-border whitespace-nowrap"
            >
              {action.label}
            </button>
          ))}
        </div>
      )}

      {/* Input area */}
      <div className="flex gap-2">
        <div className="flex-1 relative">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={handleTextareaChange}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            rows={1}
            className="w-full resize-none rounded bg-background border border-border px-3 py-2 text-sm text-text-primary placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-accent/50 focus:border-accent disabled:opacity-50 disabled:cursor-not-allowed pr-10"
            disabled={isLoading || isUploading || disabled}
          />
          <button
            onClick={handleAttachClick}
            className="absolute right-2 top-1/2 -translate-y-1/2 text-text-secondary hover:text-text-primary transition-colors p-0.5"
            aria-label="Attach file"
            disabled={isLoading || isUploading || disabled}
          >
            <Paperclip className="h-4 w-4" />
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept=".csv,.parquet,.xlsx,.xls"
            onChange={handleFileInputChange}
            className="hidden"
          />
        </div>
        <Button
          onClick={handleSend}
          disabled={!input.trim() || isLoading || isUploading || disabled}
          isLoading={isLoading}
          className="self-end"
          size="sm"
        >
          {isLoading ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <Send className="h-4 w-4" />
          )}
        </Button>
      </div>

      <div className="mt-2 text-xs text-text-secondary flex items-center justify-between">
        <div>
          <kbd className="px-1 py-0.5 rounded bg-[#1C2128] text-[#6E7681] font-mono text-xs">
            Enter
          </kbd>
          {' '}to send,{' '}
          <kbd className="px-1 py-0.5 rounded bg-[#1C2128] text-[#6E7681] font-mono text-xs">
            Shift+Enter
          </kbd>
          {' '}for new line
        </div>
        <div className="text-[#6E7681]">
          <kbd className="px-1 py-0.5 rounded bg-[#1C2128] text-[#6E7681] font-mono text-xs">
            Ctrl+K
          </kbd>
          {' '}to clear
        </div>
      </div>
    </div>
  );
};
