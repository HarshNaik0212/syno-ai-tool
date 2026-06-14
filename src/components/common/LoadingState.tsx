import React from 'react';
import { cn } from '@/utils/cn';

interface LoadingStateProps {
  variant?: 'spinner' | 'pulse' | 'skeleton' | 'table';
  text?: string;
  className?: string;
  rows?: number;
  cols?: number;
}

export const LoadingState: React.FC<LoadingStateProps> = ({
  variant = 'spinner',
  text,
  className,
  rows = 5,
  cols = 4,
}) => {
  if (variant === 'skeleton') {
    return (
      <div className={cn('space-y-3', className)}>
        {Array.from({ length: rows }).map((_, i) => (
          <div key={i} className="flex gap-3">
            {Array.from({ length: cols }).map((_, j) => (
              <div
                key={j}
                className="h-4 bg-[#1C2128] rounded animate-pulse-subtle"
                style={{ width: `${Math.random() * 60 + 40}%` }}
              />
            ))}
          </div>
        ))}
      </div>
    );
  }

  if (variant === 'table') {
    return (
      <div className={cn('space-y-2', className)}>
        {/* Header skeleton */}
        <div className="flex gap-3 pb-2 border-b border-border">
          {Array.from({ length: cols }).map((_, j) => (
            <div key={j} className="h-3 bg-[#1C2128] rounded animate-pulse-subtle flex-1" />
          ))}
        </div>
        {/* Row skeletons */}
        {Array.from({ length: rows }).map((_, i) => (
          <div key={i} className="flex gap-3">
            {Array.from({ length: cols }).map((_, j) => (
              <div key={j} className="h-4 bg-[#1C2128]/60 rounded animate-pulse-subtle flex-1" />
            ))}
          </div>
        ))}
      </div>
    );
  }

  if (variant === 'pulse') {
    return (
      <div className={cn('flex flex-col items-center justify-center py-12', className)}>
        <div className="h-8 w-8 rounded-full border-2 border-accent border-t-transparent animate-spin" />
        {text && <p className="mt-3 text-sm text-text-secondary">{text}</p>}
      </div>
    );
  }

  // Default spinner
  return (
    <div className={cn('flex items-center justify-center py-8', className)}>
      <svg className="animate-spin h-5 w-5 text-accent" fill="none" viewBox="0 0 24 24">
        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
        <path
          className="opacity-75"
          fill="currentColor"
          d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
        />
      </svg>
      {text && <span className="ml-2 text-sm text-text-secondary">{text}</span>}
    </div>
  );
};
