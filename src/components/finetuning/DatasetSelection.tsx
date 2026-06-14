/**
 * Dataset selection component for fine-tuning.
 * Shows only dataset names, downloads from HuggingFace on click (like models).
 * Compact sizing like chat page. Preview with split selector tabs.
 */
import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import finetuneApi, { DatasetInfo } from '@/api/finetuneApi';
import { Download, Check, Loader2, Table2, ChevronDown, Type, X } from 'lucide-react';

interface DatasetSelectionProps {
  modelId: string;
  selectedDataset: string | null;
  onSelectDataset: (datasetId: string) => void;
  onBack: () => void;
  onNext: () => void;
}

const DatasetPreviewModal: React.FC<{
  dataset: DatasetInfo;
  onClose: () => void;
}> = ({ dataset, onClose }) => {
  const [previewData, setPreviewData] = useState<any[]>([]);
  const [columns, setColumns] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedSplit, setSelectedSplit] = useState('train');
  const [availableSplits, setAvailableSplits] = useState<string[]>([]);
  const [splitCounts, setSplitCounts] = useState<Record<string, number>>({});
  const [totalSamples, setTotalSamples] = useState(0);

  const loadPreview = async (split: string) => {
    setIsLoading(true);
    try {
      const result = await finetuneApi.getDatasetPreview(dataset.id, 100, split);
      setPreviewData(result.preview || []);
      setAvailableSplits(result.available_splits || []);
      setSplitCounts(result.split_counts || {});
      setTotalSamples(result.total_samples || 0);
      if (result.preview && result.preview.length > 0) {
        setColumns(Object.keys(result.preview[0]));
      } else {
        setColumns([]);
      }
    } catch (err) {
      console.error('Failed to load preview:', err);
    } finally {
      setIsLoading(false);
    }
  };

  React.useEffect(() => {
    loadPreview(selectedSplit);
  }, [dataset.id, selectedSplit]);

  const handleSplitChange = (split: string) => {
    setSelectedSplit(split);
  };

  const formatSplitLabel = (split: string) => {
    return split.charAt(0).toUpperCase() + split.slice(1);
  };

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4" onClick={onClose}>
      <div
        className="bg-surface rounded border border-border max-w-5xl w-full max-h-[80vh] overflow-hidden flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header - matches DataPreview exactly */}
        <div className="flex items-center justify-between px-4 py-2 border-b border-border">
          <div className="flex items-center gap-3">
            <button
              onClick={onClose}
              className="flex items-center justify-center w-6 h-6 rounded hover:bg-background transition-colors duration-200 group"
            >
              <X className="h-4 w-4 text-text-secondary group-hover:text-text-primary transition-colors" />
            </button>
            <h3 className="text-sm font-semibold text-text-primary">{dataset.name}</h3>
            <span className="text-xs text-text-secondary bg-background px-2 py-0.5 rounded">
              {totalSamples.toLocaleString()} rows
            </span>
          </div>
        </div>

        {/* Split selector tabs - inline at top */}
        {availableSplits.length > 1 && (
          <div className="flex items-center gap-1.5 px-4 py-1.5 border-b border-border bg-[#0D1117]/30">
            <span className="text-[10px] text-text-secondary mr-1">Split:</span>
            {availableSplits.map((split) => (
              <button
                key={split}
                onClick={() => handleSplitChange(split)}
                className={`
                  px-2.5 py-0.5 text-xs rounded transition-colors
                  ${selectedSplit === split
                    ? 'bg-accent/20 text-accent font-medium'
                    : 'bg-surface-hover text-text-secondary hover:text-text-primary'
                  }
                `}
              >
                {formatSplitLabel(split)}
                {splitCounts[split] && (
                  <span className="ml-1 text-[10px] opacity-70">({splitCounts[split].toLocaleString()})</span>
                )}
              </button>
            ))}
          </div>
        )}

        {/* Stats bar */}
        <div className="flex items-center gap-4 px-4 py-1.5 border-b border-border bg-[#0D1117]/30">
          <div className="flex items-center gap-1.5 text-xs text-text-secondary">
            <Table2 className="h-3 w-3" />
            <span>{columns.length} cols</span>
          </div>
          <div className="flex items-center gap-1.5 text-xs text-text-secondary">
            <span>{dataset.size}</span>
          </div>
          {availableSplits.length > 0 && (
            <div className="flex items-center gap-1.5 text-xs text-text-secondary">
              <span>Viewing: {formatSplitLabel(selectedSplit)}</span>
            </div>
          )}
        </div>

        {/* Table - matches DataPreview exactly */}
        <div className="flex-1 overflow-auto" style={{ maxHeight: '60vh' }}>
          {isLoading ? (
            <div className="flex items-center justify-center p-8">
              <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-accent"></div>
            </div>
          ) : previewData.length === 0 ? (
            <div className="text-center p-8 text-text-secondary">
              <p className="text-sm">No data available in {formatSplitLabel(selectedSplit)} split</p>
            </div>
          ) : (
            <table className="w-full text-xs">
              <thead className="sticky top-0 bg-surface z-10">
                <tr className="border-b border-border">
                  <th className="text-left py-1.5 px-3 text-text-secondary font-medium w-10">#</th>
                  {columns.map((col) => (
                    <th key={col} className="text-left py-1.5 px-3 text-text-secondary font-medium">
                      <div className="flex items-center gap-1">
                        <Type className="h-3 w-3" />
                        {col.replace(/_/g, ' ')}
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {previewData.map((row, rowIndex) => (
                  <tr
                    key={rowIndex}
                    className="border-b border-border/30 hover:bg-[#1C2128]/20 transition-colors"
                  >
                    <td className="py-1 px-3 text-text-secondary font-mono">{rowIndex + 1}</td>
                    {columns.map((col) => (
                      <td key={col} className="py-1 px-3 text-text-primary">
                        <span className="font-mono">{String(row[col] ?? '')}</span>
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Footer */}
        <div className="px-4 py-2 border-t border-border text-[10px] text-text-secondary">
          Showing {previewData.length} of {totalSamples.toLocaleString()} samples
          {availableSplits.length > 1 && ` in ${formatSplitLabel(selectedSplit)} split`}
        </div>
      </div>
    </div>
  );
};

export const DatasetSelection: React.FC<DatasetSelectionProps> = ({
  modelId,
  selectedDataset,
  onSelectDataset,
  onBack,
  onNext
}) => {
  const [downloadingDataset, setDownloadingDataset] = useState<string | null>(null);
  const [previewDataset, setPreviewDataset] = useState<DatasetInfo | null>(null);

  const { data: datasets, isLoading, error } = useQuery({
    queryKey: ['datasets', modelId],
    queryFn: () => finetuneApi.getCompatibleDatasets(modelId)
  });

  React.useEffect(() => {
    if (datasets && !selectedDataset) {
      const downloadedDataset = datasets.find(d => d.is_downloaded);
      if (downloadedDataset) {
        onSelectDataset(downloadedDataset.id);
      }
    }
  }, [datasets, selectedDataset, onSelectDataset]);

  const handleDatasetClick = async (dataset: DatasetInfo) => {
    if (downloadingDataset) return;

    if (dataset.is_downloaded) {
      onSelectDataset(dataset.id);
      setTimeout(() => {
        onNext();
      }, 500);
      return;
    }

    setDownloadingDataset(dataset.id);

    try {
      await finetuneApi.downloadDataset(dataset.id);
      onSelectDataset(dataset.id);
      setTimeout(() => {
        onNext();
      }, 1000);
    } catch (err) {
      console.error('Failed to download dataset:', err);
    } finally {
      setDownloadingDataset(null);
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
        <p className="text-sm">Failed to load datasets</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {/* Header */}
      <div className="px-4 py-2 border-b border-border">
        <h2 className="text-sm font-semibold text-text-primary">Select Dataset</h2>
        <p className="text-xs text-text-secondary mt-0.5">
          {datasets?.some(d => d.is_downloaded)
            ? 'Dataset cached. Click to select or download another.'
            : 'Click to download from HuggingFace'
          }
        </p>
      </div>

      {/* Dataset List */}
      <div className="space-y-2 p-4">
        {datasets?.map((dataset) => {
          const isDownloading = downloadingDataset === dataset.id;
          const isSelected = selectedDataset === dataset.id;
          const isDownloaded = dataset.is_downloaded;

          return (
            <div
              key={dataset.id}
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
                  onClick={() => !isSelected && handleDatasetClick(dataset)}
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
                      {dataset.name}
                      {isDownloaded && !isSelected && (
                        <span className="ml-2 text-[10px] text-text-secondary font-normal">(Cached)</span>
                      )}
                    </div>
                    {isDownloading && (
                      <div className="text-xs text-accent mt-0.5">Downloading...</div>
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
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      setPreviewDataset(dataset);
                    }}
                    className="flex items-center gap-1.5 px-2.5 py-1 text-xs rounded bg-surface-hover hover:bg-surface-active text-text-secondary hover:text-text-primary transition-colors"
                  >
                    <Table2 className="w-3.5 h-3.5" />
                    Preview
                  </button>
                  {!isSelected && (
                    <button
                      onClick={() => handleDatasetClick(dataset)}
                      disabled={downloadingDataset !== null}
                      className="p-1.5 text-text-secondary hover:text-text-primary transition-colors disabled:opacity-50"
                    >
                      <ChevronDown className="w-4 h-4 -rotate-90" />
                    </button>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Next Button */}
      {selectedDataset && (
        <div className="px-4 py-2 border-t border-border flex justify-end">
          <button
            onClick={onNext}
            className="px-4 py-1.5 text-sm font-medium bg-accent hover:bg-accent-hover text-white rounded transition-colors"
          >
            Next: Configuration →
          </button>
        </div>
      )}

      {/* Preview Modal */}
      {previewDataset && (
        <DatasetPreviewModal
          dataset={previewDataset}
          onClose={() => setPreviewDataset(null)}
        />
      )}
    </div>
  );
};
