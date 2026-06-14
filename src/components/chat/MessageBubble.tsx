import React from 'react';
import type { ChatMessage } from '@/types';
import { cn } from '@/utils/cn';
import { format } from 'date-fns';
import { Bot, User, AlertTriangle, FileUp } from 'lucide-react';

interface MessageBubbleProps {
  message: ChatMessage;
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  const isUser = message.role === 'user';
  const isError = message.content?.startsWith('Error:') || message.content?.startsWith('ERROR:');

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="max-w-lg">
          <div className="bg-[#1C2128] rounded px-3 py-2 text-sm text-text-primary">
            {message.content}
          </div>
          <div className="text-xs text-text-secondary mt-1 text-right">
            {format(new Date(message.timestamp), 'HH:mm')}
          </div>
        </div>
      </div>
    );
  }

  // AI Assistant message
  return (
    <div className="flex gap-2">
      <div className="flex-shrink-0 mt-1">
        <div className="h-6 w-6 rounded bg-accent/20 flex items-center justify-center">
          <Bot className="h-3.5 w-3.5 text-accent" />
        </div>
      </div>
      <div className="flex-1 max-w-lg min-w-0">
        {isError ? (
          <div className="bg-error/5 border border-error/20 rounded px-3 py-2 text-sm text-error">
            <div className="flex items-start gap-2">
              <AlertTriangle className="h-4 w-4 flex-shrink-0 mt-0.5" />
              <span>{message.content.replace(/^Error:?\s*/i, '')}</span>
            </div>
          </div>
        ) : message.content ? (
          <div className="text-sm text-text-primary leading-relaxed whitespace-pre-wrap">
            {message.content}
          </div>
        ) : null}
        <div className="text-xs text-text-secondary mt-1">
          {format(new Date(message.timestamp), 'HH:mm')}
        </div>
      </div>
    </div>
  );
};

// File upload confirmation message
export const FileUploadMessage: React.FC<{ fileName: string; fileSize: string }> = ({
  fileName,
  fileSize,
}) => {
  return (
    <div className="flex gap-2">
      <div className="flex-shrink-0 mt-1">
        <div className="h-6 w-6 rounded bg-success/20 flex items-center justify-center">
          <FileUp className="h-3.5 w-3.5 text-success" />
        </div>
      </div>
      <div className="flex-1">
        <div className="bg-success/5 border border-success/20 rounded px-3 py-2 text-sm">
          <div className="font-medium text-success">File uploaded successfully</div>
          <div className="text-text-secondary mt-0.5">
            <span className="font-mono">{fileName}</span> ({fileSize})
          </div>
        </div>
      </div>
    </div>
  );
};
