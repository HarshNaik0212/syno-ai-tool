import React from 'react';
import type { ChatMessage as ChatMessageType } from '@/types/chat';
import { UserMessage } from './UserMessage';
import { AssistantMessage } from './AssistantMessage';
import { SystemMessage } from './SystemMessage';
import { OperationResultCard } from './OperationResultCard';

interface ChatMessageProps {
  message: ChatMessageType;
  onEdit?: (id: string, newContent: string) => void;
  onRetry?: (id: string) => void;
  onDelete?: (id: string) => void;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({
  message,
  onEdit,
  onRetry,
}) => {
  // System messages (centered)
  if (message.type === 'system' || message.role === 'system') {
    return <SystemMessage message={message} />;
  }

  // User messages (right-aligned)
  if (message.role === 'user') {
    return (
      <UserMessage
        message={message}
        onEdit={onEdit}
        onRetry={onRetry}
      />
    );
  }

  // Assistant messages (left-aligned)
  if (message.role === 'assistant') {
    return (
      <>
        <AssistantMessage
          message={message}
          onRetry={onRetry}
        />
        {message.operation_result && (
          <OperationResultCard result={message.operation_result} />
        )}
      </>
    );
  }

  return null;
};
