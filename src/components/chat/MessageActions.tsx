import React from 'react';
import { cn } from '@/utils/cn';
import { Copy, RotateCcw, Edit2, Check, X } from 'lucide-react';
import type { ChatMessage } from '@/types/chat';
import toast from 'react-hot-toast';

interface MessageActionsProps {
  message: ChatMessage;
  onCopy: () => void;
  onRetry?: () => void;
  onEdit?: () => void;
  showCopy?: boolean;
  showRetry?: boolean;
  showEdit?: boolean;
  className?: string;
}

export const MessageActions: React.FC<MessageActionsProps> = ({
  message,
  onCopy,
  onRetry,
  onEdit,
  showCopy = true,
  showRetry = false,
  showEdit = false,
  className,
}) => {
  const [copied, setCopied] = React.useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(message.content);
    setCopied(true);
    onCopy();
    toast.success('Copied to clipboard');
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={cn('flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity', className)}>
      {showCopy && (
        <button
          onClick={handleCopy}
          className="p-1 rounded hover:bg-[#252C33] text-text-secondary hover:text-text-primary transition-colors"
          title="Copy message"
        >
          {copied ? <Check className="h-3.5 w-3.5 text-success" /> : <Copy className="h-3.5 w-3.5" />}
        </button>
      )}
      
      {showRetry && onRetry && message.status === 'error' && (
        <button
          onClick={onRetry}
          className="p-1 rounded hover:bg-[#252C33] text-text-secondary hover:text-warning transition-colors"
          title="Retry"
        >
          <RotateCcw className="h-3.5 w-3.5" />
        </button>
      )}
      
      {showEdit && onEdit && message.role === 'user' && (
        <button
          onClick={onEdit}
          className="p-1 rounded hover:bg-[#252C33] text-text-secondary hover:text-accent transition-colors"
          title="Edit message"
        >
          <Edit2 className="h-3.5 w-3.5" />
        </button>
      )}
    </div>
  );
};
