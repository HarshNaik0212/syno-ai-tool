import React from 'react';
import { cn } from '@/utils/cn';
import type { OperationResult } from '@/types/chat';
import { Badge } from '@/components/common/Badge';
import { Button } from '@/components/common/Button';
import { Download, ChevronDown, ChevronUp, FileText } from 'lucide-react';
import apiClient from '@/api/client';
import toast from 'react-hot-toast';

interface OperationResultCardProps {
  result: OperationResult;
  className?: string;
}

const operationLabels: Record<string, string> = {
  clean_data: 'Data Cleaning',
  generate_synthetic: 'Synthetic Generation',
  profile_data: 'Data Profile',
  show_stats: 'Statistics',
  format_data: 'Data Formatting',
  augment_data: 'Data Augmentation',
  anonymize: 'Anonymization',
  export_data: 'Export',
};

export const OperationResultCard: React.FC<OperationResultCardProps> = ({ 
  result, 
  className 
}) => {
  const [expanded, setExpanded] = React.useState(false);

  const handleDownload = async () => {
    if (!result.result_file_id) {
      toast.error('No file available for download');
      return;
    }

    try {
      const sessionId = localStorage.getItem('syno_session_id');
      const response = await apiClient.get(`/download/${result.result_file_id}`, {
        params: { session_id: sessionId },
        responseType: 'blob',
      });

      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${result.operation_type}_${result.result_file_id}.parquet`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      toast.success('Download started');
    } catch (error) {
      toast.error('Failed to download file');
    }
  };

  const formatNumber = (num: number) => num.toLocaleString();

  return (
    <div className={cn('ml-8 animate-fade-in', className)}>
      <div className="bg-[#161B22] border border-border rounded-lg overflow-hidden">
        {/* Header */}
        <div className="px-3 py-2 bg-[#1C2128] border-b border-border">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Badge variant="info">
                {operationLabels[result.operation_type] || result.operation_type}
              </Badge>
              <span className="text-xs text-text-secondary">
                {result.summary}
              </span>
            </div>
            <button
              onClick={() => setExpanded(!expanded)}
              className="text-text-secondary hover:text-text-primary transition-colors"
            >
              {expanded ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {/* Stats Comparison */}
        <div className="px-3 py-2.5">
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <div className="text-xs text-text-secondary mb-1">Before</div>
              <div className="font-mono text-text-primary">
                {formatNumber(result.before_stats.rows)} rows × {result.before_stats.columns} columns
              </div>
              <div className="text-xs text-text-secondary mt-0.5">
                {result.before_stats.size_mb} MB
              </div>
            </div>
            <div>
              <div className="text-xs text-text-secondary mb-1">After</div>
              <div className="font-mono text-success">
                {formatNumber(result.after_stats.rows)} rows × {result.after_stats.columns} columns
              </div>
              <div className="text-xs text-text-secondary mt-0.5">
                {result.after_stats.size_mb} MB
              </div>
            </div>
          </div>

          {/* Changes summary */}
          <div className="mt-2 pt-2 border-t border-border">
            <div className="text-xs text-text-secondary">
              {result.before_stats.rows !== result.after_stats.rows && (
                <span className="text-success">
                  {result.after_stats.rows > result.before_stats.rows 
                    ? `+${formatNumber(result.after_stats.rows - result.before_stats.rows)} rows generated`
                    : `${formatNumber(result.before_stats.rows - result.after_stats.rows)} rows removed`
                  }
                </span>
              )}
              {result.before_stats.size_mb !== result.after_stats.size_mb && (
                <span className="ml-2 text-text-secondary">
                  • Size: {result.after_stats.size_mb > result.before_stats.size_mb ? '+' : ''}
                  {(result.after_stats.size_mb - result.before_stats.size_mb).toFixed(2)} MB
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Expanded details */}
        {expanded && result.parameters && Object.keys(result.parameters).length > 0 && (
          <div className="px-3 py-2 bg-[#0E1117] border-t border-border">
            <div className="text-xs font-medium text-text-secondary mb-1">Parameters</div>
            <pre className="text-xs font-mono text-text-primary overflow-x-auto">
              {JSON.stringify(result.parameters, null, 2)}
            </pre>
          </div>
        )}

        {/* Actions */}
        <div className="px-3 py-2 bg-[#1C2128] border-t border-border flex gap-2">
          {result.result_file_id && (
            <Button
              size="sm"
              variant="secondary"
              onClick={handleDownload}
              leftIcon={<Download className="h-3.5 w-3.5" />}
            >
              Download Result
            </Button>
          )}
          <Button
            size="sm"
            variant="ghost"
            leftIcon={<FileText className="h-3.5 w-3.5" />}
          >
            View Details
          </Button>
        </div>
      </div>
    </div>
  );
};
