import React from 'react';
import type { Model } from '@/types';
import { Card } from '@/components/common/Card';
import { Badge } from '@/components/common/Badge';
import { Button } from '@/components/common/Button';
import { cn } from '@/utils/cn';
import { formatDate } from '@/utils/formatters';
import {
  Brain,
  Calendar,
  BarChart3,
  Target,
  Shield,
  Clock,
  Trash2,
  CheckCircle2,
} from 'lucide-react';

interface ModelCardProps {
  model: Model;
  onDelete?: (id: string) => void;
  onClick?: () => void;
  className?: string;
}

export const ModelCard: React.FC<ModelCardProps> = ({
  model,
  onDelete,
  onClick,
  className,
}) => {
  const statusColor =
    model.status === 'ready' ? 'success' : model.status === 'failed' ? 'error' : 'warning';

  return (
    <Card
      className={cn(
        'hover:border-[#30363D] transition-colors cursor-pointer',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-3" onClick={onClick}>
        <div className="flex items-center gap-2">
          <div className="h-8 w-8 rounded bg-accent/20 flex items-center justify-center">
            <Brain className="h-4 w-4 text-accent" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-text-primary">{model.name}</h3>
            <div className="text-xs text-text-secondary">{model.type}</div>
          </div>
        </div>
        <div className="flex items-center gap-1">
          {model.is_active && (
            <Badge variant="success" dot>
              Active
            </Badge>
          )}
          <Badge variant={statusColor} dot>
            {model.status}
          </Badge>
        </div>
      </div>

      {/* Metadata */}
      <div className="space-y-2 mb-3" onClick={onClick}>
        <div className="flex items-center gap-2 text-xs text-text-secondary">
          <Calendar className="h-3.5 w-3.5" />
          <span>Created {formatDate(model.created_at)}</span>
        </div>

        {/* Metrics */}
        {model.metrics && (
          <div className="grid grid-cols-2 gap-2">
            {model.metrics.quality_score != null && (
              <div className="bg-[#0D1117]/50 rounded p-2">
                <div className="flex items-center gap-1.5">
                  <Target className="h-3 w-3 text-accent" />
                  <span className="text-xs text-text-secondary">Quality</span>
                </div>
                <div className="text-sm font-semibold text-text-primary mt-0.5">
                  {model.metrics.quality_score}%
                </div>
              </div>
            )}
            {model.metrics.column_correlation != null && (
              <div className="bg-[#0D1117]/50 rounded p-2">
                <div className="flex items-center gap-1.5">
                  <BarChart3 className="h-3 w-3 text-accent" />
                  <span className="text-xs text-text-secondary">Correlation</span>
                </div>
                <div className="text-sm font-semibold text-text-primary mt-0.5">
                  {(model.metrics.column_correlation * 100).toFixed(1)}%
                </div>
              </div>
            )}
            {model.metrics.category_coverage != null && (
              <div className="bg-[#0D1117]/50 rounded p-2">
                <div className="flex items-center gap-1.5">
                  <Shield className="h-3 w-3 text-accent" />
                  <span className="text-xs text-text-secondary">Coverage</span>
                </div>
                <div className="text-sm font-semibold text-text-primary mt-0.5">
                  {(model.metrics.category_coverage * 100).toFixed(1)}%
                </div>
              </div>
            )}
            {model.metrics.boundary_adherence != null && (
              <div className="bg-[#0D1117]/50 rounded p-2">
                <div className="flex items-center gap-1.5">
                  <Target className="h-3 w-3 text-accent" />
                  <span className="text-xs text-text-secondary">Boundary</span>
                </div>
                <div className="text-sm font-semibold text-text-primary mt-0.5">
                  {(model.metrics.boundary_adherence * 100).toFixed(1)}%
                </div>
              </div>
            )}
          </div>
        )}

        {/* Training info */}
        {model.metrics?.training_time_ms != null && (
          <div className="flex items-center gap-1.5 text-xs text-text-secondary">
            <Clock className="h-3 w-3" />
            <span>Training: {Math.round(model.metrics.training_time_ms / 1000)}s</span>
            {model.metrics.epochs && <span>• {model.metrics.epochs} epochs</span>}
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="flex items-center gap-2 pt-2 border-t border-border">
        <Button variant="secondary" size="sm" className="flex-1">
          View Details
        </Button>
        {onDelete && (
          <Button
            variant="ghost"
            size="sm"
            onClick={(e) => {
              e.stopPropagation();
              if (confirm(`Delete model "${model.name}"?`)) {
                onDelete(model.id);
              }
            }}
          >
            <Trash2 className="h-3.5 w-3.5 text-error" />
          </Button>
        )}
      </div>
    </Card>
  );
};
