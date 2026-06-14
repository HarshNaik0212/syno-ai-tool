import React from 'react';
import type { Dataset } from '@/types';
import { Card } from '@/components/common/Card';
import { Badge } from '@/components/common/Badge';
import { formatBytes, formatNumber, formatDate } from '@/utils/formatters';
import {
  Rows,
  Columns,
  HardDrive,
  AlertTriangle,
  Copy,
  CheckCircle2,
} from 'lucide-react';

interface DatasetStatsProps {
  dataset: Dataset;
  className?: string;
}

export const DatasetStats: React.FC<DatasetStatsProps> = ({ dataset, className }) => {
  const qualityScore = dataset.quality_score ?? 0;
  const qualityColor =
    qualityScore >= 80 ? 'text-success' : qualityScore >= 60 ? 'text-warning' : 'text-error';

  return (
    <div className={className}>
      {/* Quality Score */}
      <Card className="mb-3">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-sm font-medium text-text-primary">Quality Score</div>
            <div className={cn('text-2xl font-bold mt-1', qualityColor)}>
              {qualityScore}%
            </div>
          </div>
          <div className="h-16 w-16 relative">
            <svg width="64" height="64" className="transform -rotate-90">
              <circle cx="32" cy="32" r="28" fill="none" stroke="currentColor" strokeWidth="6" className="text-[#30363D]" />
              <circle
                cx="32"
                cy="32"
                r="28"
                fill="none"
                stroke="currentColor"
                strokeWidth="6"
                strokeDasharray={28 * 2 * Math.PI}
                strokeDashoffset={28 * 2 * Math.PI - (qualityScore / 100) * 28 * 2 * Math.PI}
                strokeLinecap="round"
                className={qualityColor}
              />
            </svg>
          </div>
        </div>
      </Card>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 gap-2">
        <Card className="flex items-center gap-3">
          <Rows className="h-5 w-5 text-accent" />
          <div>
            <div className="text-lg font-semibold text-text-primary">
              {formatNumber(dataset.rows)}
            </div>
            <div className="text-xs text-text-secondary">Rows</div>
          </div>
        </Card>

        <Card className="flex items-center gap-3">
          <Columns className="h-5 w-5 text-accent" />
          <div>
            <div className="text-lg font-semibold text-text-primary">
              {dataset.columns}
            </div>
            <div className="text-xs text-text-secondary">Columns</div>
          </div>
        </Card>

        <Card className="flex items-center gap-3">
          <HardDrive className="h-5 w-5 text-accent" />
          <div>
            <div className="text-lg font-semibold text-text-primary">
              {formatBytes(dataset.size_bytes)}
            </div>
            <div className="text-xs text-text-secondary">Size</div>
          </div>
        </Card>

        <Card className="flex items-center gap-3">
          <AlertTriangle className="h-5 w-5 text-warning" />
          <div>
            <div className="text-lg font-semibold text-text-primary">
              {formatNumber(dataset.missing_values ?? 0)}
            </div>
            <div className="text-xs text-text-secondary">Missing</div>
          </div>
        </Card>

        <Card className="flex items-center gap-3 col-span-2">
          <Copy className="h-5 w-5 text-warning" />
          <div>
            <div className="text-lg font-semibold text-text-primary">
              {formatNumber(dataset.duplicates ?? 0)}
            </div>
            <div className="text-xs text-text-secondary">Duplicate rows</div>
          </div>
        </Card>
      </div>

      {/* Metadata */}
      <Card className="mt-3" title="Metadata">
        <div className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-text-secondary">Format</span>
            <Badge variant="neutral">{dataset.format.toUpperCase()}</Badge>
          </div>
          <div className="flex justify-between">
            <span className="text-text-secondary">Created</span>
            <span className="text-text-primary">{formatDate(dataset.created_at)}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-text-secondary">Last updated</span>
            <span className="text-text-primary">{formatDate(dataset.updated_at)}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-text-secondary">Status</span>
            <Badge variant={dataset.is_active ? 'success' : 'neutral'} dot>
              {dataset.is_active ? 'Active' : 'Inactive'}
            </Badge>
          </div>
        </div>
      </Card>
    </div>
  );
};

function cn(...classes: (string | undefined | false)[]) {
  return classes.filter(Boolean).join(' ');
}
