import React, { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import finetuneApi from '@/api/finetuneApi';
import { Brain, Download, Sparkles, Clock, CheckCircle, Trash2 } from 'lucide-react';

interface FinetunedModel {
  job_id: string;
  model_id: string;
  dataset_id: string;
  training_time: number;
  final_loss: number;
  created_at: number;
  status: string;
}

export const FinetunedModels: React.FC = () => {
  const queryClient = useQueryClient();
  const { data: models, isLoading } = useQuery({
    queryKey: ['finetuned-models'],
    queryFn: finetuneApi.getCompletedModels,
    refetchInterval: 5000
  });

  const [downloadingModel, setDownloadingModel] = useState<{ jobId: string; type: string } | null>(null);
  const [deletingModel, setDeletingModel] = useState<string | null>(null);

  const handleDownload = async (jobId: string, merged: boolean) => {
    const type = merged ? 'merged' : 'adapter';
    setDownloadingModel({ jobId, type });
    
    try {
      const blob = await finetuneApi.downloadModel(jobId, merged);
      
      // Auto-download: create link and trigger
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `finetuned_${jobId}${merged ? '_merged' : ''}.zip`;
      document.body.appendChild(link);
      link.click();
      
      // Cleanup
      setTimeout(() => {
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
      }, 100);
      
      setDownloadingModel(null);
    } catch (err) {
      console.error('Download error:', err);
      setDownloadingModel(null);
      alert('Failed to download model. Please try again.');
    }
  };

  const handleDelete = async (jobId: string) => {
    if (!confirm(`Are you sure you want to delete this model?\n\nModel: ${jobId}\n\nThis action cannot be undone.`)) {
      return;
    }

    setDeletingModel(jobId);
    try {
      await finetuneApi.deleteModel(jobId);
      // Invalidate query to refresh the list
      queryClient.invalidateQueries({ queryKey: ['finetuned-models'] });
    } catch (err) {
      console.error('Delete error:', err);
      alert('Failed to delete model. Please try again.');
    } finally {
      setDeletingModel(null);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center p-12">
        <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-accent"></div>
      </div>
    );
  }

  if (!models || models.length === 0) {
    return (
      <div className="text-center p-8 text-text-secondary">
        <Brain className="w-12 h-12 mx-auto mb-3 opacity-50" />
        <p className="text-sm mb-1">No fine-tuned models yet</p>
        <p className="text-xs">Go to Fine-Tune page to train your first model</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {/* Header */}
      <div className="px-4 py-2 border-b border-border">
        <h2 className="text-sm font-semibold text-text-primary flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-accent" />
          Fine-Tuned Models
        </h2>
        <p className="text-xs text-text-secondary mt-0.5">{models.length} model(s) trained</p>
      </div>

      {/* Model List */}
      <div className="space-y-2 p-4">
        {models.map((model) => (
          <div
            key={model.job_id}
            className="rounded border border-border bg-surface overflow-hidden"
          >
            {/* Model Info */}
            <div className="px-3 py-2">
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center gap-2 min-w-0 flex-1">
                  <div className="p-1.5 bg-accent/20 rounded flex-shrink-0">
                    <Brain className="w-4 h-4 text-accent" />
                  </div>
                  <div className="min-w-0">
                    <h3 className="text-sm font-medium text-text-primary truncate">{model.model_id}</h3>
                    <p className="text-[10px] text-text-secondary">{model.job_id}</p>
                  </div>
                </div>
                <div className="flex items-center gap-1 flex-shrink-0">
                  <CheckCircle className="w-4 h-4 text-green-500" />
                  <button
                    onClick={() => handleDelete(model.job_id)}
                    disabled={deletingModel === model.job_id}
                    className="p-1.5 text-text-secondary hover:text-red-500 transition-colors disabled:opacity-50"
                    title="Delete model"
                  >
                    {deletingModel === model.job_id ? (
                      <div className="animate-spin rounded-full h-3.5 w-3.5 border-b-2 border-current"></div>
                    ) : (
                      <Trash2 className="w-3.5 h-3.5" />
                    )}
                  </button>
                </div>
              </div>

              {/* Metadata */}
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="flex items-center gap-1.5 text-text-secondary">
                  <Sparkles className="w-3.5 h-3.5" />
                  <span className="truncate">Trained on: <span className="text-text-primary font-medium">{model.dataset_id}</span></span>
                </div>
                <div className="flex items-center gap-1.5 text-text-secondary">
                  <Clock className="w-3.5 h-3.5" />
                  <span>Time: {model.training_time.toFixed(0)}s</span>
                </div>
              </div>
              <div className="mt-1 text-[10px] text-text-secondary">
                Loss: <span className="text-text-primary font-mono">{model.final_loss.toFixed(4)}</span>
              </div>
            </div>

            {/* Download Actions */}
            <div className="flex gap-2 px-3 py-2 border-t border-border bg-surface-dark">
              <button
                onClick={() => handleDownload(model.job_id, true)}
                disabled={downloadingModel !== null}
                className="flex-1 flex items-center justify-center gap-2 px-3 py-1.5 bg-accent hover:bg-accent-hover text-white text-xs font-medium rounded transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {downloadingModel?.jobId === model.job_id && downloadingModel?.type === 'merged' ? (
                  <>
                    <div className="animate-spin rounded-full h-3.5 w-3.5 border-b-2 border-white"></div>
                    <span>Downloading...</span>
                  </>
                ) : (
                  <>
                    <Download className="w-3.5 h-3.5" />
                    <div className="text-left">
                      <div>Merged Model</div>
                      <div className="text-[10px] opacity-80">Complete (~100MB)</div>
                    </div>
                  </>
                )}
              </button>
              <button
                onClick={() => handleDownload(model.job_id, false)}
                disabled={downloadingModel !== null}
                className="flex-1 flex items-center justify-center gap-2 px-3 py-1.5 bg-surface-hover hover:bg-surface-active text-text-primary text-xs font-medium rounded border border-border transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {downloadingModel?.jobId === model.job_id && downloadingModel?.type === 'adapter' ? (
                  <>
                    <div className="animate-spin rounded-full h-3.5 w-3.5 border-b-2 border-current"></div>
                    <span>Downloading...</span>
                  </>
                ) : (
                  <>
                    <Download className="w-3.5 h-3.5" />
                    <div className="text-left">
                      <div>Adapter Only</div>
                      <div className="text-[10px] text-text-secondary">Lightweight (~10MB)</div>
                    </div>
                  </>
                )}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
