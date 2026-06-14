/**
 * Training progress visualization with real-time updates.
 * Compact sizing like chat page.
 */
import React, { useEffect, useState } from 'react';
import finetuneApi, { TrainingProgress } from '@/api/finetuneApi';
import { Loader, CheckCircle, XCircle, Clock, Activity, Logs } from 'lucide-react';

interface TrainingProgressDisplayProps {
  jobId: string;
  onComplete: () => void;
  onCancel: () => void;
}

export const TrainingProgressDisplay: React.FC<TrainingProgressDisplayProps> = ({
  jobId,
  onComplete,
  onCancel
}) => {
  const [progress, setProgress] = useState<TrainingProgress | null>(null);

  useEffect(() => {
    const fetchProgress = async () => {
      try {
        const data = await finetuneApi.getTrainingProgress(jobId);
        setProgress(data);

        if (data.status === 'completed') {
          onComplete();
        }
      } catch (err) {
        console.error('Failed to fetch progress:', err);
      }
    };

    fetchProgress();
    const interval = setInterval(fetchProgress, 2000);

    return () => clearInterval(interval);
  }, [jobId, onComplete]);

  const handleCancel = async () => {
    try {
      await finetuneApi.cancelTraining(jobId);
    } catch (err) {
      console.error('Failed to cancel training:', err);
    }
  };

  if (!progress) {
    return (
      <div className="flex items-center justify-center p-12">
        <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-accent"></div>
      </div>
    );
  }

  const getStatusIcon = () => {
    switch (progress.status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-500" />;
      case 'cancelled':
        return <XCircle className="w-5 h-5 text-yellow-500" />;
      default:
        return <Loader className="w-5 h-5 text-accent animate-spin" />;
    }
  };

  const getStatusColor = () => {
    switch (progress.status) {
      case 'completed': return 'text-green-500';
      case 'failed': return 'text-red-500';
      case 'cancelled': return 'text-yellow-500';
      default: return 'text-accent';
    }
  };

  const formatTime = (seconds: number | null) => {
    if (!seconds) return '--:--';
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const isTraining = !['completed', 'failed', 'cancelled'].includes(progress.status);

  return (
    <div className="space-y-3">
      {/* Header */}
      <div className="px-4 py-2 border-b border-border">
        <div className="flex items-center gap-2">
          {getStatusIcon()}
          <div>
            <h2 className={`text-sm font-semibold ${getStatusColor()}`}>
              {progress.status === 'completed' ? 'Training Complete' :
               progress.status === 'failed' ? 'Training Failed' :
               progress.status === 'cancelled' ? 'Training Cancelled' :
               'Training in Progress'}
            </h2>
            <p className="text-xs text-text-secondary mt-0.5">{progress.current_step}</p>
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      {isTraining && (
        <div className="px-4 py-3 space-y-2">
          <div className="flex justify-between items-center">
            <span className="text-xs text-text-secondary">Progress</span>
            <span className="text-xs font-mono text-text-primary">{progress.progress_percent.toFixed(1)}%</span>
          </div>
          <div className="w-full bg-surface-hover rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-accent h-full transition-all duration-500"
              style={{ width: `${progress.progress_percent}%` }}
            />
          </div>

          <div className="grid grid-cols-3 gap-2 text-center">
            <div className="bg-surface rounded border border-border p-2">
              <div className="flex items-center justify-center gap-1 text-text-secondary mb-1">
                <Clock className="w-3 h-3" />
                <span className="text-[10px]">Elapsed</span>
              </div>
              <div className="text-xs font-mono text-text-primary">{formatTime(progress.duration_seconds)}</div>
            </div>
            <div className="bg-surface rounded border border-border p-2">
              <div className="flex items-center justify-center gap-1 text-text-secondary mb-1">
                <Activity className="w-3 h-3" />
                <span className="text-[10px]">ETA</span>
              </div>
              <div className="text-xs font-mono text-text-primary">{formatTime(progress.eta_seconds)}</div>
            </div>
            <div className="bg-surface rounded border border-border p-2">
              <div className="flex items-center justify-center gap-1 text-text-secondary mb-1">
                <Loader className="w-3 h-3" />
                <span className="text-[10px]">Epoch</span>
              </div>
              <div className="text-xs font-mono text-text-primary">{progress.current_epoch}/{progress.total_epochs}</div>
            </div>
          </div>
        </div>
      )}

      {/* Training Loss */}
      {progress.current_loss !== null && (
        <div className="px-4">
          <div className="bg-surface rounded border border-border p-3">
            <div className="text-[10px] text-text-secondary mb-1">Training Loss</div>
            <div className="text-sm font-mono text-accent">{progress.current_loss.toFixed(4)}</div>
          </div>
        </div>
      )}

      {/* Completed Metrics */}
      {progress.status === 'completed' && progress.metrics && (
        <div className="px-4">
          <div className="grid grid-cols-2 gap-2">
            <div className="bg-surface rounded border border-border p-3">
              <div className="text-[10px] text-text-secondary mb-1">Final Loss</div>
              <div className="text-sm font-mono text-accent">{progress.metrics.final_loss?.toFixed(4)}</div>
            </div>
            <div className="bg-surface rounded border border-border p-3">
              <div className="text-[10px] text-text-secondary mb-1">Training Time</div>
              <div className="text-sm font-mono text-green-500">{formatTime(progress.metrics.training_time)}</div>
            </div>
            <div className="bg-surface rounded border border-border p-3">
              <div className="text-[10px] text-text-secondary mb-1">Samples</div>
              <div className="text-sm font-mono text-text-primary">{progress.metrics.samples_trained}</div>
            </div>
            <div className="bg-surface rounded border border-border p-3">
              <div className="text-[10px] text-text-secondary mb-1">Model Size</div>
              <div className="text-sm font-mono text-text-primary">{progress.metrics.merged_model_size_mb?.toFixed(1)} MB</div>
            </div>
          </div>
        </div>
      )}

      {/* Error Message */}
      {progress.error_message && (
        <div className="px-4">
          <div className="bg-red-500/10 border border-red-500/30 rounded p-3">
            <div className="text-[10px] text-red-400 mb-1">Error</div>
            <div className="text-xs text-text-primary">{progress.error_message}</div>
          </div>
        </div>
      )}

      {/* Training Logs */}
      {progress.logs && progress.logs.length > 0 && (
        <div className="px-4">
          <div className="flex items-center gap-1.5 mb-2">
            <Logs className="w-3.5 h-3.5 text-text-secondary" />
            <span className="text-xs font-medium text-text-secondary">Logs</span>
          </div>
          <div className="bg-surface-dark rounded border border-border p-2 max-h-32 overflow-y-auto">
            {progress.logs.slice(-5).map((log, idx) => (
              <div key={idx} className="text-[10px] text-text-secondary font-mono py-0.5">
                {log}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Cancel Button */}
      {isTraining && (
        <div className="px-4 py-2 border-t border-border flex justify-end">
          <button
            onClick={handleCancel}
            className="px-4 py-1.5 text-sm font-medium bg-red-500 hover:bg-red-600 text-white rounded transition-colors"
          >
            Cancel Training
          </button>
        </div>
      )}
    </div>
  );
};
