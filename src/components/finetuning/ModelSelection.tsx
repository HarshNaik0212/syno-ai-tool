/**
 * Model selection component for fine-tuning.
 * Compact sizing like chat page. Shows only model names, downloads on click.
 */
import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import finetuneApi, { ModelInfo } from '@/api/finetuneApi';
import { Download, Check, Loader2, ChevronRight } from 'lucide-react';

interface ModelSelectionProps {
  selectedModel: string | null;
  onSelectModel: (modelId: string) => void;
  onNext: () => void;
}

export const ModelSelection: React.FC<ModelSelectionProps> = ({
  selectedModel,
  onSelectModel,
  onNext
}) => {
  const [downloadingModel, setDownloadingModel] = useState<string | null>(null);
  const [downloadProgress, setDownloadProgress] = useState<string>('');

  const { data: models, isLoading, error } = useQuery({
    queryKey: ['models'],
    queryFn: finetuneApi.getModels
  });

  const handleModelClick = async (model: ModelInfo) => {
    if (downloadingModel) return;

    if (model.is_downloaded) {
      onSelectModel(model.id);
      setTimeout(() => {
        onNext();
      }, 500);
      return;
    }

    setDownloadingModel(model.id);
    setDownloadProgress('Starting download...');

    try {
      setDownloadProgress(`Downloading ${model.name} (${model.size_mb} MB)...`);
      await finetuneApi.downloadModelToCache(model.id);
      setDownloadProgress('Download complete!');
      onSelectModel(model.id);
      setTimeout(() => {
        onNext();
      }, 1000);
    } catch (err) {
      console.error('Failed to download model:', err);
      setDownloadProgress('Download failed. Please try again.');
    } finally {
      setDownloadingModel(null);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center p-12">
        <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-accent"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center p-8 text-text-secondary">
        <p className="text-sm">Failed to load models</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {/* Header */}
      <div className="px-4 py-2 border-b border-border">
        <h2 className="text-sm font-semibold text-text-primary">Choose a Model</h2>
        <p className="text-xs text-text-secondary mt-0.5">
          {models?.some(m => m.is_downloaded)
            ? 'Model cached. Click to select or download another.'
            : 'Click to download (~30 seconds)'
          }
        </p>
      </div>

      {/* Model List */}
      <div className="space-y-2 p-4">
        {models?.map((model) => {
          const isDownloading = downloadingModel === model.id;
          const isSelected = selectedModel === model.id;
          const isDownloaded = model.is_downloaded;

          return (
            <div
              key={model.id}
              className={`
                rounded border transition-all duration-200
                ${isSelected
                  ? 'border-accent bg-accent/10'
                  : isDownloading
                  ? 'border-accent/50 bg-accent/5'
                  : isDownloaded
                  ? 'border-border bg-surface hover:border-border-hover cursor-pointer'
                  : 'border-border bg-surface hover:border-border-hover cursor-pointer'
                }
              `}
            >
              <div className="flex items-center justify-between px-3 py-2">
                <div 
                  className="flex items-center gap-3 flex-1 min-w-0 cursor-pointer"
                  onClick={() => !isSelected && handleModelClick(model)}
                >
                  <div className={`
                    w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0
                    ${isSelected ? 'bg-accent' : isDownloading ? 'bg-accent/50' : 'bg-surface-hover'}
                  `}>
                    {isSelected ? (
                      <Check className="w-3.5 h-3.5 text-white" />
                    ) : isDownloading ? (
                      <Loader2 className="w-3.5 h-3.5 text-accent animate-spin" />
                    ) : (
                      <Download className="w-3.5 h-3.5 text-text-secondary" />
                    )}
                  </div>
                  
                  <div className="min-w-0 flex-1">
                    <div className="text-sm font-medium text-text-primary truncate">
                      {model.name}
                      {isDownloaded && !isSelected && (
                        <span className="ml-2 text-[10px] text-text-secondary font-normal">({model.cached_size_mb} MB)</span>
                      )}
                    </div>
                    {isDownloading && (
                      <div className="text-xs text-accent mt-0.5">{downloadProgress}</div>
                    )}
                    {isDownloaded && !isSelected && !isDownloading && (
                      <div className="text-[10px] text-text-secondary mt-0.5">Click to select</div>
                    )}
                  </div>
                </div>

                <div className="flex items-center gap-2 flex-shrink-0">
                  {isSelected && (
                    <span className="text-xs text-accent font-medium">Ready ✓</span>
                  )}
                  {!isSelected && (
                    <button
                      onClick={() => handleModelClick(model)}
                      className="p-1.5 text-text-secondary hover:text-text-primary transition-colors"
                    >
                      <ChevronRight className="w-4 h-4" />
                    </button>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {selectedModel && (
        <div className="px-4 py-2 border-t border-border flex justify-end">
          <button
            onClick={onNext}
            className="px-4 py-1.5 text-sm font-medium bg-accent hover:bg-accent-hover text-white rounded transition-colors"
          >
            Next: Select Dataset →
          </button>
        </div>
      )}
    </div>
  );
};
