import React from 'react';
import { cn } from '@/utils/cn';
import { formatDistanceToNow } from 'date-fns';
import type { ChatMessage } from '@/types/chat';
import { MessageActions } from './MessageActions';

interface UserMessageProps {
  message: ChatMessage;
  onEdit?: (id: string, newContent: string) => void;
  onRetry?: (id: string) => void;
  className?: string;
}

export const UserMessage: React.FC<UserMessageProps> = ({ 
  message, 
  onEdit, 
  onRetry,
  className 
}) => {
  const [isEditing, setIsEditing] = React.useState(false);
  const [editContent, setEditContent] = React.useState(message.content);
  const textareaRef = React.useRef<HTMLTextAreaElement>(null);

  const handleSave = () => {
    if (editContent.trim() && onEdit) {
      onEdit(message.id, editContent.trim());
      setIsEditing(false);
    }
  };

  const handleCancel = () => {
    setIsEditing(false);
    setEditContent(message.content);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSave();
    }
    if (e.key === 'Escape') {
      handleCancel();
    }
  };

  React.useEffect(() => {
    if (isEditing && textareaRef.current) {
      textareaRef.current.focus();
    }
  }, [isEditing]);

  if (isEditing) {
    return (
      <div className={cn('flex justify-end animate-fade-in', className)}>
        <div className="max-w-lg w-full">
          <div className="bg-[#1C2128] rounded px-3 py-2 border border-accent/30">
            <textarea
              ref={textareaRef}
              value={editContent}
              onChange={(e) => setEditContent(e.target.value)}
              onKeyDown={handleKeyDown}
              className="w-full bg-transparent text-sm text-text-primary resize-none focus:outline-none"
              rows={Math.min(editContent.split('\n').length, 5)}
            />
            <div className="flex gap-2 mt-2 justify-end">
              <button
                onClick={handleCancel}
                className="px-2 py-1 text-xs rounded bg-[#252C33] text-text-secondary hover:text-text-primary transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleSave}
                className="px-2 py-1 text-xs rounded bg-accent text-white hover:bg-accent/90 transition-colors"
              >
                Save & Send
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className={cn('flex justify-end group animate-fade-in', className)}>
      <div className="max-w-lg">
        <div className={cn(
          'bg-[#1C2128] rounded px-3 py-2 text-sm text-text-primary',
          message.status === 'error' && 'border border-error/30'
        )}>
          {message.content}
        </div>
        <div className="flex items-center justify-end gap-2 mt-1">
          <span className="text-xs text-text-secondary">
            {formatDistanceToNow(new Date(message.timestamp), { addSuffix: true })}
          </span>
          <MessageActions
            message={message}
            onCopy={() => {}}
            onRetry={() => onRetry?.(message.id)}
            onEdit={() => setIsEditing(true)}
            showRetry={message.status === 'error'}
            showEdit
          />
        </div>
        {message.status === 'error' && (
          <div className="text-xs text-error mt-1">
            Failed to send • Click retry to send again
          </div>
        )}
        {message.status === 'queued' && (
          <div className="text-xs text-warning mt-1">
            Queued • Waiting for previous operation to complete
          </div>
        )}
      </div>
    </div>
  );
};
