import React from 'react';
import { cn } from '@/utils/cn';
import { Search, X, Filter } from 'lucide-react';
import type { ChatState } from '@/types/chat';

interface ChatHistorySearchProps {
  query: string;
  onQueryChange: (query: string) => void;
  filterType: ChatState['filterType'];
  onFilterChange: (filter: ChatState['filterType']) => void;
  onClear: () => void;
  className?: string;
}

const filterOptions: Array<{ label: string; value: ChatState['filterType'] }> = [
  { label: 'All', value: 'all' },
  { label: 'Operations', value: 'operation' },
  { label: 'Conversations', value: 'conversation' },
  { label: 'System', value: 'system' },
];

export const ChatHistorySearch: React.FC<ChatHistorySearchProps> = ({
  query,
  onQueryChange,
  filterType,
  onFilterChange,
  onClear,
  className,
}) => {
  const [isOpen, setIsOpen] = React.useState(false);
  const inputRef = React.useRef<HTMLInputElement>(null);

  React.useEffect(() => {
    if (isOpen && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isOpen]);

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="p-1.5 rounded hover:bg-[#252C33] text-text-secondary hover:text-text-primary transition-colors"
        title="Search chat history"
      >
        <Search className="h-4 w-4" />
      </button>
    );
  }

  return (
    <div className={cn('flex items-center gap-2 animate-fade-in', className)}>
      {/* Search input */}
      <div className="flex-1 relative">
        <Search className="absolute left-2 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-text-secondary" />
        <input
          ref={inputRef}
          type="text"
          value={query}
          onChange={(e) => onQueryChange(e.target.value)}
          placeholder="Search messages..."
          className="w-full pl-7 pr-7 py-1.5 text-sm bg-[#1C2128] border border-border rounded text-text-primary placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-accent/50 focus:border-accent"
        />
        {query && (
          <button
            onClick={() => onQueryChange('')}
            className="absolute right-2 top-1/2 -translate-y-1/2 text-text-secondary hover:text-text-primary"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        )}
      </div>

      {/* Filter dropdown */}
      <div className="relative">
        <select
          value={filterType}
          onChange={(e) => onFilterChange(e.target.value as ChatState['filterType'])}
          className="appearance-none pl-2 pr-6 py-1.5 text-xs bg-[#1C2128] border border-border rounded text-text-primary focus:outline-none focus:ring-2 focus:ring-accent/50 cursor-pointer"
        >
          {filterOptions.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        <Filter className="absolute right-2 top-1/2 -translate-y-1/2 h-3 w-3 text-text-secondary pointer-events-none" />
      </div>

      {/* Close button */}
      <button
        onClick={() => {
          setIsOpen(false);
          onClear();
        }}
        className="p-1.5 rounded hover:bg-[#252C33] text-text-secondary hover:text-text-primary transition-colors"
        title="Close search"
      >
        <X className="h-4 w-4" />
      </button>
    </div>
  );
};
