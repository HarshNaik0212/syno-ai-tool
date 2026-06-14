/**
 * Hyperparameters display and training configuration component.
 * Compact sizing like chat page.
 */
import React from 'react';
import { useQuery } from '@tanstack/react-query';
import finetuneApi from '@/api/finetuneApi';
import { Settings, Code, BookOpen, ChevronRight } from 'lucide-react';

interface HyperparametersDisplayProps {
  modelId: string;
  datasetId: string;
  onBack: () => void;
  onStartTraining: () => void;
}

export const HyperparametersDisplay: React.FC<HyperparametersDisplayProps> = ({
  modelId,
  datasetId,
  onBack,
  onStartTraining
}) => {
  const { data: config, isLoading, error } = useQuery({
    queryKey: ['training-config', modelId],
    queryFn: () => finetuneApi.getTrainingConfig(modelId)
  });

  const [showCode, setShowCode] = React.useState(false);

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
        <p className="text-sm">Failed to load configuration</p>
      </div>
    );
  }

  if (!config) return null;

  return (
    <div className="space-y-3">
      {/* Header */}
      <div className="px-4 py-2 border-b border-border">
        <h2 className="text-sm font-semibold text-text-primary">Review Configuration</h2>
        <p className="text-xs text-text-secondary mt-0.5">Fixed hyperparameters optimized for CPU training</p>
      </div>

      {/* Config Summary */}
      <div className="grid grid-cols-2 gap-2 p-4">
        <div className="rounded border border-border bg-surface p-3">
          <div className="flex items-center gap-2 mb-2">
            <Settings className="w-3.5 h-3.5 text-accent" />
            <span className="text-xs font-medium text-text-secondary">Model</span>
          </div>
          <div className="text-sm text-text-primary">{config.model_name}</div>
          <div className="text-[10px] text-text-secondary mt-0.5">{config.task_type}</div>
        </div>

        <div className="rounded border border-border bg-surface p-3">
          <div className="flex items-center gap-2 mb-2">
            <BookOpen className="w-3.5 h-3.5 text-accent" />
            <span className="text-xs font-medium text-text-secondary">Dataset</span>
          </div>
          <div className="text-sm text-text-primary truncate">{datasetId}</div>
          <div className="text-[10px] text-text-secondary mt-0.5">~{config.estimated_time_minutes} min training</div>
        </div>
      </div>

      {/* Hyperparameters */}
      <div className="px-4">
        <h3 className="text-xs font-medium text-text-secondary mb-2">Hyperparameters</h3>
        <div className="grid grid-cols-3 gap-2">
          {Object.entries(config.hyperparameters).slice(0, 6).map(([key, value]) => (
            <div key={key} className="rounded border border-border bg-surface p-2">
              <div className="text-[10px] text-text-secondary mb-0.5">{key}</div>
              <div className="text-xs font-mono text-accent">{value}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Training Steps */}
      <div className="px-4">
        <h3 className="text-xs font-medium text-text-secondary mb-2">Training Steps</h3>
        <div className="space-y-1.5">
          {[
            'Load base model and tokenizer',
            'Load and preprocess dataset',
            'Apply LoRA adapters',
            'Train for 3 epochs',
            'Save fine-tuned model'
          ].map((step, idx) => (
            <div key={idx} className="flex items-center gap-2 text-sm text-text-primary">
              <div className="w-5 h-5 rounded-full bg-accent/20 text-accent flex items-center justify-center text-[10px] font-bold">
                {idx + 1}
              </div>
              <span>{step}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Code Preview Toggle */}
      <div className="px-4">
        <button
          onClick={() => setShowCode(!showCode)}
          className="flex items-center gap-2 text-xs text-text-secondary hover:text-text-primary transition-colors"
        >
          <Code className="w-3.5 h-3.5" />
          {showCode ? 'Hide' : 'Show'} training code
          <ChevronRight className={`w-3.5 h-3.5 transition-transform ${showCode ? 'rotate-90' : ''}`} />
        </button>
      </div>

      {showCode && config.code_template && (
        <div className="px-4">
          <div className="bg-surface-dark rounded border border-border p-3 overflow-x-auto max-h-48 overflow-y-auto">
            <pre className="text-[10px] text-text-secondary font-mono whitespace-pre">{config.code_template}</pre>
          </div>
        </div>
      )}

      {/* Actions */}
      <div className="px-4 py-2 border-t border-border flex justify-between">
        <button
          onClick={onBack}
          className="px-4 py-1.5 text-sm font-medium bg-surface-hover hover:bg-surface-active text-text-primary rounded border border-border transition-colors"
        >
          ← Back
        </button>
        <button
          onClick={onStartTraining}
          className="px-4 py-1.5 text-sm font-medium bg-accent hover:bg-accent-hover text-white rounded transition-colors"
        >
          🚀 Start Fine-Tuning
        </button>
      </div>
    </div>
  );
};
