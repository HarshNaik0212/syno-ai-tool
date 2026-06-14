/**
 * Main fine-tuning workflow page.
 * Compact sizing matching the chat page.
 */
import React, { useState } from 'react';
import { ModelSelection } from '@/components/finetuning/ModelSelection';
import { DatasetSelection } from '@/components/finetuning/DatasetSelection';
import { HyperparametersDisplay } from '@/components/finetuning/HyperparametersDisplay';
import { TrainingProgressDisplay } from '@/components/finetuning/TrainingProgressDisplay';
import finetuneApi from '@/api/finetuneApi';
import { Brain, Database, Settings, Play, CheckCircle } from 'lucide-react';

type WorkflowStep = 'model' | 'dataset' | 'config' | 'training' | 'complete';

export const FineTuningPage: React.FC = () => {
  const [currentStep, setCurrentStep] = useState<WorkflowStep>('model');
  const [selectedModel, setSelectedModel] = useState<string | null>(null);
  const [selectedDataset, setSelectedDataset] = useState<string | null>(null);
  const [trainingJobId, setTrainingJobId] = useState<string | null>(null);

  const handleModelSelected = (modelId: string) => {
    setSelectedModel(modelId);
  };

  const handleDatasetSelected = (datasetId: string) => {
    setSelectedDataset(datasetId);
  };

  const handleStartTraining = async () => {
    if (!selectedModel || !selectedDataset) return;

    try {
      const result = await finetuneApi.startTraining(selectedModel, selectedDataset);
      setTrainingJobId(result.job_id);
      setCurrentStep('training');
    } catch (err) {
      console.error('Failed to start training:', err);
      alert('Failed to start training. Please try again.');
    }
  };

  const handleTrainingComplete = () => {
    setCurrentStep('complete');
  };

  const handleBackToModels = () => {
    setCurrentStep('model');
    setSelectedModel(null);
    setSelectedDataset(null);
    setTrainingJobId(null);
  };

  const handleBackToDatasets = () => {
    setCurrentStep('dataset');
    setSelectedDataset(null);
  };

  // Progress steps
  const steps = [
    { id: 'model', label: 'Model', icon: Brain },
    { id: 'dataset', label: 'Dataset', icon: Database },
    { id: 'config', label: 'Config', icon: Settings },
    { id: 'training', label: 'Training', icon: Play },
    { id: 'complete', label: 'Done', icon: CheckCircle }
  ];

  const getCurrentStepIndex = () => steps.findIndex(s => s.id === currentStep);

  return (
    <div className="flex-1 flex flex-col min-w-0 bg-background h-full">
      {/* Header */}
      <div className="px-4 py-2 border-b border-border flex-shrink-0">
        <h1 className="text-sm font-semibold text-text-primary">Fine-Tune Models</h1>
        <p className="text-xs text-text-secondary mt-0.5">
          Train small models on your data in ~3 minutes
        </p>
      </div>

      {/* Progress Steps */}
      {currentStep !== 'complete' && (
        <div className="px-4 py-2 border-b border-border flex-shrink-0">
          <div className="flex items-center gap-2">
            {steps.map((step, idx) => {
              const Icon = step.icon;
              const isActive = step.id === currentStep;
              const isCompleted = idx < getCurrentStepIndex();
              const isPending = idx > getCurrentStepIndex();

              return (
                <React.Fragment key={step.id}>
                  <div className="flex items-center gap-1.5">
                    <div className={`
                      w-5 h-5 rounded-full flex items-center justify-center
                      ${isActive ? 'bg-accent text-white' : ''}
                      ${isCompleted ? 'bg-green-500 text-white' : ''}
                      ${isPending ? 'bg-surface-hover text-text-secondary' : ''}
                    `}>
                      <Icon className="w-3 h-3" />
                    </div>
                    <span className={`
                      text-xs font-medium
                      ${isActive ? 'text-accent' : ''}
                      ${isCompleted ? 'text-green-500' : ''}
                      ${isPending ? 'text-text-secondary' : ''}
                    `}>
                      {step.label}
                    </span>
                  </div>
                  {idx < 4 && (
                    <div className={`
                      flex-1 h-0.5 mx-1
                      ${isCompleted ? 'bg-green-500' : 'bg-border'}
                    `} />
                  )}
                </React.Fragment>
              );
            })}
          </div>
        </div>
      )}

      {/* Content - Scrollable */}
      <div className="flex-1 overflow-y-auto min-h-0">
        <div className="max-w-3xl mx-auto">
          {currentStep === 'model' && (
            <ModelSelection
              selectedModel={selectedModel}
              onSelectModel={handleModelSelected}
              onNext={() => setCurrentStep('dataset')}
            />
          )}

          {currentStep === 'dataset' && selectedModel && (
            <DatasetSelection
              modelId={selectedModel}
              selectedDataset={selectedDataset}
              onSelectDataset={handleDatasetSelected}
              onBack={handleBackToModels}
              onNext={() => setCurrentStep('config')}
            />
          )}

          {currentStep === 'config' && selectedModel && selectedDataset && (
            <HyperparametersDisplay
              modelId={selectedModel}
              datasetId={selectedDataset}
              onBack={handleBackToDatasets}
              onStartTraining={handleStartTraining}
            />
          )}

          {currentStep === 'training' && trainingJobId && (
            <TrainingProgressDisplay
              jobId={trainingJobId}
              onComplete={handleTrainingComplete}
              onCancel={handleBackToModels}
            />
          )}

          {currentStep === 'complete' && (
            <div className="text-center p-8">
              <CheckCircle className="w-12 h-12 text-green-500 mx-auto mb-3" />
              <h2 className="text-lg font-semibold text-text-primary mb-2">Training Complete!</h2>
              <p className="text-sm text-text-secondary mb-4">Your model is ready. Go to Models page to download it.</p>
              <button
                onClick={handleBackToModels}
                className="px-4 py-1.5 text-sm font-medium bg-accent hover:bg-accent-hover text-white rounded transition-colors"
              >
                Start New Training
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
