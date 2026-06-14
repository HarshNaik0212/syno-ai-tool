import React from 'react';
import { useUIStore } from '@/stores/uiStore';
import { useDatasets, useOperations, useUndo, useHealth, useDatasetData } from '@/hooks/api';
import { Card } from '@/components/common/Card';
import { Badge } from '@/components/common/Badge';
import { Button } from '@/components/common/Button';
import { LoadingState } from '@/components/common/LoadingState';
import { cn } from '@/utils/cn';
import {
  formatBytes,
  formatNumber,
  formatRelative,
  getOperationLabel,
} from '@/utils/formatters';
import {
  Undo2,
  BarChart3,
  AlertTriangle,
  Copy,
  Zap,
  ArrowRight,
  CheckCircle2,
  XCircle,
  Clock,
  Download,
} from 'lucide-react';

// Circular progress component
const CircularProgress: React.FC<{ value: number; size?: number; strokeWidth?: number }> = ({
  value,
  size = 48,
  strokeWidth = 4,
}) => {
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const offset = circumference - (value / 100) * circumference;
  const color = value >= 80 ? 'text-success' : value >= 60 ? 'text-warning' : 'text-error';

  return (
    <svg width={size} height={size} className="transform -rotate-90">
      <circle
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        stroke="currentColor"
        strokeWidth={strokeWidth}
        className="text-[#30363D]"
      />
      <circle
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        stroke="currentColor"
        strokeWidth={strokeWidth}
        strokeDasharray={circumference}
        strokeDashoffset={offset}
        strokeLinecap="round"
        className={color}
      />
    </svg>
  );
};

export const RightPanel: React.FC = () => {
  const rightPanelOpen = useUIStore((s) => s.rightPanelOpen);
  const activeDataset = useUIStore((s) => s.activeDataset);
  const { data: datasetsData, isLoading: datasetsLoading } = useDatasets();
  const { data: operationsData, isLoading: operationsLoading } = useOperations({ limit: 5 });
  const { mutate: undo, isPending: undoPending } = useUndo();
  const { data: health } = useHealth();

  // Fetch real dataset stats
  const { data: datasetData } = useDatasetData(activeDataset?.id || null, 1, 0);
  const realStats = datasetData?.stats;

  if (!rightPanelOpen) return null;

  const datasets = datasetsData?.datasets || [];
  const operations = operationsData?.operations || [];
  const dataset = activeDataset || datasets.find((d) => d.is_active) || datasets[0];

  // Use real stats if available, fallback to dataset object
  const rows = realStats?.total_rows ?? dataset?.rows ?? 0;
  const columns = realStats?.total_columns ?? dataset?.columns ?? 0;
  const sizeBytes = realStats?.size_bytes ?? dataset?.size_bytes ?? 0;
  const missing = realStats?.total_nulls ?? dataset?.missing_values ?? 0;
  const duplicates = realStats?.duplicate_rows ?? 0;
  
  // Calculate quality score from real data - STRICT scoring
  const totalCells = rows * columns;
  
  let qualityScore = 100;
  
  if (totalCells > 0) {
    // Null penalty - STRICT: even 1 null drops score significantly
    if (missing > 0) {
      const nullPercentage = (missing / totalCells) * 100;
      // Base penalty for having any nulls at all
      qualityScore -= 5;
      // Additional penalty scaled by percentage
      qualityScore -= Math.max(nullPercentage * 2, 2);
      // Extra penalty if many nulls
      if (nullPercentage > 5) qualityScore -= 10;
      if (nullPercentage > 15) qualityScore -= 15;
    }
    
    // Duplicate penalty - STRICT: even 1 duplicate drops score
    if (duplicates > 0) {
      const duplicatePercentage = (duplicates / rows) * 100;
      // Base penalty for having any duplicates at all
      qualityScore -= 5;
      // Additional penalty scaled by count
      qualityScore -= Math.max(duplicates * 1, 3);
      // Extra penalty if many duplicates
      if (duplicatePercentage > 5) qualityScore -= 10;
      if (duplicatePercentage > 15) qualityScore -= 15;
    }
    
    // Column completeness penalty
    const nullCounts = realStats?.null_counts || {};
    const emptyColumns = Object.entries(nullCounts).filter(
      ([_, count]) => rows > 0 && (count as number) / rows > 0.5
    ).length;
    if (emptyColumns > 0) {
      qualityScore -= emptyColumns * 10;
    }
    
    // Penalize columns with ANY nulls
    const columnsWithNulls = Object.entries(nullCounts).filter(
      ([_, count]) => (count as number) > 0
    ).length;
    if (columnsWithNulls > 0) {
      qualityScore -= columnsWithNulls * 2;
    }
    
    // Size consistency penalty
    if (sizeBytes === 0 && rows > 0) {
      qualityScore -= 10;
    }
  }
  
  const finalQualityScore = Math.max(0, Math.min(100, Math.round(qualityScore)));

  return (
    <aside className="w-70 border-l border-border bg-surface flex-shrink-0 overflow-y-auto">
      <div className="p-3 space-y-3">
        {/* Dataset Stats */}
        <Card title="Dataset Stats">
          {dataset ? (
            <div className="space-y-3">
              {/* Quality score */}
              <div className="flex items-center gap-3">
                <div className="relative">
                  <CircularProgress value={finalQualityScore} />
                  <span className="absolute inset-0 flex items-center justify-center text-xs font-semibold">
                    {finalQualityScore}%
                  </span>
                </div>
                <div>
                  <div className="text-sm font-medium text-text-primary">Quality Score</div>
                  <div className="text-xs text-text-secondary">Nulls, duplicates & completeness</div>
                </div>
              </div>

              {/* Stats grid */}
              <div className="grid grid-cols-2 gap-2">
                <div className="bg-[#0D1117]/50 rounded p-2">
                  <div className="text-lg font-semibold text-text-primary">
                    {formatNumber(rows)}
                  </div>
                  <div className="text-xs text-text-secondary">Rows</div>
                </div>
                <div className="bg-[#0D1117]/50 rounded p-2">
                  <div className="text-lg font-semibold text-text-primary">
                    {columns}
                  </div>
                  <div className="text-xs text-text-secondary">Columns</div>
                </div>
                <div className="bg-[#0D1117]/50 rounded p-2">
                  <div className="text-lg font-semibold text-text-primary">
                    {formatBytes(sizeBytes)}
                  </div>
                  <div className="text-xs text-text-secondary">Size</div>
                </div>
                <div className="bg-[#0D1117]/50 rounded p-2">
                  <div className="text-lg font-semibold text-text-primary">
                    {formatNumber(missing)}
                  </div>
                  <div className="text-xs text-text-secondary">Missing</div>
                </div>
              </div>

              {duplicates > 0 && (
                <div className="flex items-center gap-2 text-xs text-warning bg-warning/5 rounded p-2">
                  <AlertTriangle className="h-3 w-3" />
                  <span>{duplicates} duplicate rows detected</span>
                </div>
              )}
            </div>
          ) : (
            <div className="text-sm text-text-secondary text-center py-4">
              No dataset available
            </div>
          )}
        </Card>

        {/* Operation History */}
        <Card
          title="Recent Operations"
          action={
            <Button variant="ghost" size="sm" onClick={() => undo()} disabled={undoPending || operations.length === 0}>
              <Undo2 className="h-3 w-3 mr-1" />
              Undo
            </Button>
          }
        >
          {operationsLoading ? (
            <LoadingState variant="skeleton" rows={3} cols={2} />
          ) : operations.length === 0 ? (
            <div className="text-sm text-text-secondary text-center py-4">
              No operations yet
            </div>
          ) : (
            <div className="space-y-2">
              {operations.slice(0, 5).map((op) => {
                const statusIcon =
                  op.status === 'completed' ? (
                    <CheckCircle2 className="h-3 w-3 text-success" />
                  ) : op.status === 'failed' ? (
                    <XCircle className="h-3 w-3 text-error" />
                  ) : op.status === 'undone' ? (
                    <Undo2 className="h-3 w-3 text-text-secondary" />
                  ) : (
                    <Clock className="h-3 w-3 text-warning" />
                  );

                return (
                  <div
                    key={op.id}
                    className="flex items-start gap-2 p-2 rounded bg-[#0D1117]/30 hover:bg-[#1C2128]/30 transition-colors"
                  >
                    <div className="mt-0.5">{statusIcon}</div>
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-medium text-text-primary truncate">
                        {getOperationLabel(op.type)}
                      </div>
                      <div className="text-xs text-text-secondary">
                        {formatRelative(op.created_at)}
                      </div>
                    </div>
                    <Badge
                      variant={
                        op.status === 'completed'
                          ? 'success'
                          : op.status === 'failed'
                          ? 'error'
                          : op.status === 'undone'
                          ? 'neutral'
                          : 'warning'
                      }
                    >
                      {op.status}
                    </Badge>
                  </div>
                );
              })}
            </div>
          )}
        </Card>

        {/* Quick Actions */}
        <Card title="Quick Actions">
          <div className="space-y-2">
            <Button variant="secondary" size="sm" className="w-full" leftIcon={<BarChart3 className="h-3.5 w-3.5" />}>
              Show Statistics
            </Button>
            <Button variant="secondary" size="sm" className="w-full" leftIcon={<Zap className="h-3.5 w-3.5" />}>
              Clean Data
            </Button>
            <Button variant="secondary" size="sm" className="w-full" leftIcon={<Copy className="h-3.5 w-3.5" />}>
              Generate Synthetic
            </Button>
            <Button variant="secondary" size="sm" className="w-full" leftIcon={<Download className="h-3.5 w-3.5" />}>
              Export Dataset
            </Button>
          </div>
        </Card>

        {/* API Status */}
        <Card title="System Status">
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-sm text-text-secondary">Backend</span>
              <Badge
                variant={
                  health?.status === 'healthy'
                    ? 'success'
                    : health?.status === 'degraded'
                    ? 'warning'
                    : 'error'
                }
                dot
              >
                {health?.status || 'Unknown'}
              </Badge>
            </div>
            {health && (
              <>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-text-secondary">Version</span>
                  <span className="text-sm font-mono text-text-primary">{health.version}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-text-secondary">Uptime</span>
                  <span className="text-sm text-text-primary">
                    {health?.uptime_seconds
                      ? `${Math.floor(health.uptime_seconds / 3600)}h ${Math.floor((health.uptime_seconds % 3600) / 60)}m`
                      : '--'}
                  </span>
                </div>
              </>
            )}
          </div>
        </Card>
      </div>
    </aside>
  );
};
