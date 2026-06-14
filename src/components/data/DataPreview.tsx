import React from 'react';
import { useUIStore } from '@/stores/uiStore';
import { useDatasetData } from '@/hooks/api';
import { Button } from '@/components/common/Button';
import { Badge } from '@/components/common/Badge';
import { cn } from '@/utils/cn';
import { capitalize } from '@/utils/formatters';
import {
  Search,
  Filter,
  Download,
  ChevronDown,
  ChevronUp,
  Type,
  Database,
  AlertCircle,
  Rows,
  HardDrive,
} from 'lucide-react';

interface DataPreviewProps {
  className?: string;
}

export const DataPreview: React.FC<DataPreviewProps> = ({ className }) => {
  const activeDataset = useUIStore((s) => s.activeDataset);
  const toggleDataPreview = useUIStore((s) => s.toggleDataPreview);
  const [searchTerm, setSearchTerm] = React.useState('');
  const [sortColumn, setSortColumn] = React.useState<string | null>(null);
  const [sortAsc, setSortAsc] = React.useState(true);

  // Fetch actual dataset data
  const { data: datasetResponse, isLoading } = useDatasetData(
    activeDataset?.id || null,
    100, // limit
    0    // offset
  );

  if (!activeDataset) {
    return (
      <div className={cn('border-t border-border bg-surface p-8 text-center', className)}>
        <p className="text-sm text-text-secondary">Select a dataset to preview</p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className={cn('border-t border-border bg-surface p-8 text-center', className)}>
        <p className="text-sm text-text-secondary">Loading data preview...</p>
      </div>
    );
  }

  if (!datasetResponse || !datasetResponse.data) {
    return (
      <div className={cn('border-t border-border bg-surface p-8 text-center', className)}>
        <p className="text-sm text-error">Failed to load dataset data</p>
      </div>
    );
  }

  const { columns, data, total_rows, stats } = datasetResponse;

  // Filter data based on search
  const filteredData = searchTerm
    ? data.filter((row) =>
        columns.some((col) =>
          String(row[col] ?? '').toLowerCase().includes(searchTerm.toLowerCase())
        )
      )
    : data;

  const formatBytes = (bytes: number | undefined | null) => {
    if (!bytes || bytes === 0 || isNaN(bytes)) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${Math.round((bytes / Math.pow(k, i)) * 100) / 100} ${sizes[i]}`;
  };

  return (
    <div className={cn('bg-surface flex flex-col h-full', className)}>
      {/* Header with real stats */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-border">
        <div className="flex items-center gap-3">
          <button
            onClick={toggleDataPreview}
            className="flex items-center justify-center w-6 h-6 rounded hover:bg-background transition-colors duration-200 group"
            aria-label="Collapse data preview"
          >
            <ChevronDown className="h-4 w-4 text-text-secondary group-hover:text-text-primary transition-colors" />
          </button>
          <h3 className="text-sm font-semibold text-text-primary">Data Preview</h3>
          <Badge variant="neutral">
            {total_rows?.toLocaleString()} rows
          </Badge>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" leftIcon={<Download className="h-3.5 w-3.5" />}>
            Download
          </Button>
        </div>
      </div>

      {/* Real stats bar */}
      {stats && (
        <div className="flex items-center gap-4 px-4 py-1.5 border-b border-border bg-[#0D1117]/30">
          <div className="flex items-center gap-1.5 text-xs text-text-secondary">
            <Rows className="h-3 w-3" />
            <span>{stats.total_rows?.toLocaleString()} rows</span>
          </div>
          <div className="flex items-center gap-1.5 text-xs text-text-secondary">
            <Database className="h-3 w-3" />
            <span>{stats.total_columns} cols</span>
          </div>
          <div className="flex items-center gap-1.5 text-xs text-text-secondary">
            <HardDrive className="h-3 w-3" />
            <span>{formatBytes(stats.size_bytes)}</span>
          </div>
          {stats.total_nulls > 0 && (
            <div className="flex items-center gap-1.5 text-xs text-warning">
              <AlertCircle className="h-3 w-3" />
              <span>{stats.total_nulls?.toLocaleString()} nulls</span>
            </div>
          )}
          {stats.duplicate_rows > 0 && (
            <div className="flex items-center gap-1.5 text-xs text-warning">
              <AlertCircle className="h-3 w-3" />
              <span>{stats.duplicate_rows?.toLocaleString()} duplicates</span>
            </div>
          )}
        </div>
      )}

      {/* Search and filter bar */}
      <div className="flex items-center gap-2 px-4 py-2 border-b border-border">
        <div className="relative flex-1">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-text-secondary" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search data..."
            className="w-full rounded bg-background border border-border pl-8 pr-3 py-1 text-xs text-text-primary placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-accent/50"
          />
        </div>
        <Button variant="ghost" size="sm" leftIcon={<Filter className="h-3.5 w-3.5" />}>
          Filter
        </Button>
      </div>

      {/* Table */}
      <div className="flex-1 overflow-auto" style={{ maxHeight: '400px' }}>
        <table className="w-full text-xs">
          <thead className="sticky top-0 bg-surface z-10">
            <tr className="border-b border-border">
              <th className="text-left py-1.5 px-3 text-text-secondary font-medium w-10">#</th>
              {columns.map((col) => (
                <th
                  key={col}
                  className="text-left py-1.5 px-3 text-text-secondary font-medium cursor-pointer hover:text-text-primary transition-colors"
                  onClick={() => {
                    if (sortColumn === col) {
                      setSortAsc(!sortAsc);
                    } else {
                      setSortColumn(col);
                      setSortAsc(true);
                    }
                  }}
                >
                  <div className="flex items-center gap-1">
                    <Type className="h-3 w-3" />
                    {capitalize(col)}
                    {sortColumn === col && (
                      sortAsc ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />
                    )}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filteredData.map((row, rowIndex) => (
              <tr
                key={rowIndex}
                className="border-b border-border/30 hover:bg-[#1C2128]/20 transition-colors"
              >
                <td className="py-1 px-3 text-text-secondary font-mono">{rowIndex + 1}</td>
                {columns.map((col) => (
                  <td key={col} className="py-1 px-3 text-text-primary">
                    {row[col] === null ? (
                      <span className="text-[#484F58] italic">null</span>
                    ) : (
                      <span className="font-mono">{String(row[col])}</span>
                    )}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
