import React from 'react';
import { cn } from '@/utils/cn';

interface TableProps {
  headers: string[];
  rows: (string | React.ReactNode)[][];
  className?: string;
  onRowClick?: (index: number) => void;
  isLoading?: boolean;
}

export const Table: React.FC<TableProps> = ({
  headers,
  rows,
  className,
  onRowClick,
  isLoading = false,
}) => {
  if (isLoading) {
    return (
      <div className={cn('overflow-x-auto', className)}>
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border">
              {headers.map((h, i) => (
                <th key={i} className="text-left py-2 px-3 font-medium text-text-secondary">
                  <div className="h-3 w-16 bg-[#1C2128] rounded animate-pulse-subtle" />
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {Array.from({ length: 5 }).map((_, i) => (
              <tr key={i} className="border-b border-border/50">
                {headers.map((_, j) => (
                  <td key={j} className="py-2 px-3">
                    <div className="h-3 bg-[#1C2128]/60 rounded animate-pulse-subtle" style={{ width: `${Math.random() * 60 + 30}%` }} />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  return (
    <div className={cn('overflow-x-auto', className)}>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border">
            {headers.map((header, i) => (
              <th
                key={i}
                className="text-left py-2 px-3 font-medium text-text-secondary text-xs uppercase tracking-wider"
              >
                {header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 ? (
            <tr>
              <td colSpan={headers.length} className="py-8 text-center text-text-secondary">
                No data available
              </td>
            </tr>
          ) : (
            rows.map((row, rowIndex) => (
              <tr
                key={rowIndex}
                className={cn(
                  'border-b border-border/50 transition-colors',
                  onRowClick && 'cursor-pointer hover:bg-[#1C2128]/30'
                )}
                onClick={() => onRowClick?.(rowIndex)}
              >
                {row.map((cell, cellIndex) => (
                  <td key={cellIndex} className="py-2 px-3 text-text-primary">
                    {cell}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
};
