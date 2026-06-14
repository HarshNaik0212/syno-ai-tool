import React from 'react';
import { useAllOperations } from '@/hooks/api';
import type { Operation } from '@/types';
import { Card } from '@/components/common/Card';
import { Badge } from '@/components/common/Badge';
import { LoadingState } from '@/components/common/LoadingState';
import { formatRelative, formatDuration, getOperationLabel, formatNumber } from '@/utils/formatters';
import {
  CheckCircle2,
  XCircle,
  Clock,
  Undo2,
  ArrowRight,
  Filter,
  Search,
  Sparkles,
  Copy,
  BarChart3,
  Download,
  Settings2,
  Trash2,
  ArrowUpCircle,
  Type,
  Zap,
  Database,
} from 'lucide-react';

const operationIcons: Record<string, React.ReactNode> = {
  clean_data: <Sparkles className="h-4 w-4" />,
  generate_synthetic: <Copy className="h-4 w-4" />,
  show_stats: <BarChart3 className="h-4 w-4" />,
  export_data: <Download className="h-4 w-4" />,
  save: <Download className="h-4 w-4" />,
  remove_nulls: <Trash2 className="h-4 w-4" />,
  deduplicate: <ArrowUpCircle className="h-4 w-4" />,
  normalize: <Settings2 className="h-4 w-4" />,
  encode_categoricals: <Type className="h-4 w-4" />,
  impute_missing: <Zap className="h-4 w-4" />,
  custom: <Settings2 className="h-4 w-4" />,
  create_row: <Database className="h-4 w-4" />,
  update_row: <Settings2 className="h-4 w-4" />,
  delete_row: <Trash2 className="h-4 w-4" />,
  drop_column: <Trash2 className="h-4 w-4" />,
  add_column: <Database className="h-4 w-4" />,
  slice_data: <Settings2 className="h-4 w-4" />,
  filter_data: <Filter className="h-4 w-4" />,
  sort_data: <ArrowUpCircle className="h-4 w-4" />,
  group_data: <BarChart3 className="h-4 w-4" />,
  validate_data: <CheckCircle2 className="h-4 w-4" />,
  anonymize: <Settings2 className="h-4 w-4" />,
  format_data: <Type className="h-4 w-4" />,
  augment_data: <Zap className="h-4 w-4" />,
  merge_data: <Copy className="h-4 w-4" />,
};

const OperationTimelineItem: React.FC<{
  operation: any;
  isExpanded: boolean;
  onToggle: () => void;
}> = ({ operation, isExpanded, onToggle }) => {
  const statusIcon =
    operation.status === 'completed' ? (
      <CheckCircle2 className="h-4 w-4 text-success" />
    ) : operation.status === 'failed' ? (
      <XCircle className="h-4 w-4 text-error" />
    ) : operation.status === 'undone' ? (
      <Undo2 className="h-4 w-4 text-text-secondary" />
    ) : (
      <Clock className="h-4 w-4 text-warning" />
    );

  const statusBadge =
    operation.status === 'completed'
      ? 'success'
      : operation.status === 'failed'
      ? 'error'
      : operation.status === 'undone'
      ? 'neutral'
      : 'warning';

  // Extract before/after stats from result_summary or parameters
  const params = operation.parameters || {};
  const summary = operation.result_summary || '';

  return (
    <div className="relative">
      {/* Timeline line */}
      <div className="absolute left-5 top-10 bottom-0 w-px bg-border last:bottom-auto last:h-5" />

      <div className="flex gap-4">
        {/* Icon */}
        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-surface border border-border flex items-center justify-center z-10">
          {statusIcon}
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0 pb-4">
          <button
            onClick={onToggle}
            className="w-full text-left"
          >
            <div className="flex items-center gap-2 mb-1">
              <span className="text-text-secondary">
                {operationIcons[operation.type] || <Settings2 className="h-4 w-4" />}
              </span>
              <span className="text-sm font-medium text-text-primary">
                {getOperationLabel(operation.type)}
              </span>
              <Badge variant={statusBadge} dot>
                {operation.status}
              </Badge>
            </div>
            <div className="flex items-center gap-3 text-xs text-text-secondary">
              {operation.input_dataset_name && (
                <>
                  <Database className="h-3 w-3" />
                  <span className="font-mono text-text-primary">{operation.input_dataset_name}</span>
                  {operation.output_dataset_name && operation.output_dataset_name !== operation.input_dataset_name && (
                    <>
                      <ArrowRight className="h-3 w-3" />
                      <span className="font-mono text-accent">{operation.output_dataset_name}</span>
                    </>
                  )}
                  <span>•</span>
                </>
              )}
              <span>{formatRelative(operation.created_at)}</span>
            </div>
          </button>

          {/* Expanded details */}
          {isExpanded && (
            <div className="mt-3 bg-[#0D1117]/50 rounded p-3 space-y-2">
              {/* Dataset info */}
              {(operation.input_dataset_name || operation.output_dataset_name) && (
                <div className="flex items-center gap-2 text-xs">
                  <span className="text-text-secondary">Dataset:</span>
                  <span className="text-text-primary font-mono">
                    {operation.input_dataset_name || 'N/A'}
                  </span>
                  {operation.output_dataset_name && operation.output_dataset_name !== operation.input_dataset_name && (
                    <>
                      <ArrowRight className="h-3 w-3 text-text-secondary" />
                      <span className="text-accent font-mono">
                        {operation.output_dataset_name}
                      </span>
                    </>
                  )}
                </div>
              )}

              {/* Result summary */}
              {summary && (
                <div className="text-xs text-text-primary">
                  <span className="text-text-secondary">Result: </span>
                  {summary}
                </div>
              )}

              {/* Parameters */}
              {Object.keys(params).length > 0 && (
                <div>
                  <div className="text-text-secondary text-xs mb-1">Parameters</div>
                  <pre className="text-xs text-text-primary bg-background rounded p-2 overflow-x-auto font-mono">
                    {JSON.stringify(params, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export const OperationTimeline: React.FC = () => {
  const { data, isLoading } = useAllOperations();
  const [expandedId, setExpandedId] = React.useState<string | null>(null);
  const [filterType, setFilterType] = React.useState<string>('all');
  const [searchTerm, setSearchTerm] = React.useState('');

  const operations = data?.operations || [];

  const filtered = operations.filter((op: any) => {
    const matchesType = filterType === 'all' || op.type === filterType;
    const matchesSearch =
      !searchTerm ||
      op.type.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (op.command && op.command.toLowerCase().includes(searchTerm.toLowerCase())) ||
      (op.input_dataset_name && op.input_dataset_name.toLowerCase().includes(searchTerm.toLowerCase()));
    return matchesType && matchesSearch;
  });

  const operationTypes = Array.from(new Set(operations.map((o: any) => o.type)));

  return (
    <div className="p-4 space-y-3">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold text-text-primary">Operation History</h2>
          <p className="text-xs text-text-secondary mt-0.5">{operations.length} total operations</p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-2">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-text-secondary" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search operations..."
            className="w-full rounded bg-surface border border-border pl-8 pr-3 py-1.5 text-sm text-text-primary placeholder:text-text-secondary focus:outline-none focus:ring-2 focus:ring-accent/50"
          />
        </div>
        <div className="relative">
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="appearance-none rounded bg-surface border border-border px-3 py-1.5 pr-8 text-sm text-text-primary focus:outline-none focus:ring-2 focus:ring-accent/50"
          >
            <option value="all">All types</option>
            {operationTypes.map((type: string) => (
              <option key={type} value={type}>
                {getOperationLabel(type)}
              </option>
            ))}
          </select>
          <Filter className="absolute right-2 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-text-secondary pointer-events-none" />
        </div>
      </div>

      {/* Timeline */}
      <Card>
        {isLoading ? (
          <LoadingState variant="skeleton" rows={5} cols={2} />
        ) : filtered.length === 0 ? (
          <div className="text-center py-8">
            <p className="text-text-secondary">
              {operations.length === 0 ? 'No operations yet' : 'No operations match your filters'}
            </p>
          </div>
        ) : (
          <div className="py-2">
            {filtered.map((op: any) => (
              <OperationTimelineItem
                key={op.id}
                operation={op}
                isExpanded={expandedId === op.id}
                onToggle={() => setExpandedId(expandedId === op.id ? null : op.id)}
              />
            ))}
          </div>
        )}
      </Card>
    </div>
  );
};
