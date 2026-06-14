import React from 'react';
import { cn } from '@/utils/cn';
import { Bot } from 'lucide-react';

interface TypingIndicatorProps {
  text?: string;
  className?: string;
}

export const TypingIndicator: React.FC<TypingIndicatorProps> = ({ 
  text = 'AI is thinking', 
  className 
}) => {
  return (
    <div className={cn('flex gap-2 animate-fade-in', className)}>
      <div className="flex-shrink-0 mt-1">
        <div className="h-6 w-6 rounded bg-accent/20 flex items-center justify-center">
          <Bot className="h-3.5 w-3.5 text-accent" />
        </div>
      </div>
      <div className="bg-[#1C2128] rounded px-3 py-2.5">
        <div className="flex items-center gap-2">
          <span className="text-sm text-text-secondary">{text}</span>
          <div className="flex gap-1">
            <span className="typing-dot" />
            <span className="typing-dot" />
            <span className="typing-dot" />
          </div>
        </div>
      </div>
    </div>
  );
};
