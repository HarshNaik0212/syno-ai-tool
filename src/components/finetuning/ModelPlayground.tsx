/**
 * Model playground for testing fine-tuned models.
 */
import React, { useState } from 'react';
import finetuneApi, { TestResult, CompletedModel } from '@/api/finetuneApi';
import { Send, Download, RotateCcw, Sparkles } from 'lucide-react';

interface ModelPlaygroundProps {
  model: CompletedModel;
  onBack: () => void;
}

export const ModelPlayground: React.FC<ModelPlaygroundProps> = ({ model, onBack }) => {
  const [inputText, setInputText] = useState('');
  const [maxLength, setMaxLength] = useState(100);
  const [result, setResult] = useState<TestResult | null>(null);
  const [isTesting, setIsTesting] = useState(false);
  const [isDownloading, setIsDownloading] = useState(false);

  const handleTest = async () => {
    if (!inputText.trim()) return;

    setIsTesting(true);
    try {
      const testResult = await finetuneApi.testModel(model.job_id, inputText, maxLength);
      setResult(testResult);
    } catch (err) {
      console.error('Failed to test model:', err);
      alert('Failed to test model. Please try again.');
    } finally {
      setIsTesting(false);
    }
  };

  const handleDownload = async (merged: boolean = true) => {
    setIsDownloading(true);
    try {
      const blob = await finetuneApi.downloadModel(model.job_id, merged);
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `finetuned_${model.job_id}${merged ? '_merged' : ''}.zip`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Failed to download model:', err);
      alert('Failed to download model. Please try again.');
    } finally {
      setIsDownloading(false);
    }
  };

  const handleReset = () => {
    setInputText('');
    setResult(null);
    setMaxLength(100);
  };

  return (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <h2 className="text-3xl font-bold text-white mb-2">Model Playground</h2>
        <p className="text-gray-400">Test your fine-tuned model before downloading</p>
      </div>

      {/* Model Info */}
      <div className="bg-gray-800 p-5 rounded-lg border border-gray-700">
        <h3 className="text-lg font-bold text-white mb-3">Model Information</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
          <div>
            <div className="text-gray-400">Base Model</div>
            <div className="text-white font-medium">{model.model_id}</div>
          </div>
          <div>
            <div className="text-gray-400">Dataset</div>
            <div className="text-white font-medium">{model.dataset_id}</div>
          </div>
          <div>
            <div className="text-gray-400">Training Time</div>
            <div className="text-white font-medium">{model.training_time.toFixed(0)}s</div>
          </div>
          <div>
            <div className="text-gray-400">Final Loss</div>
            <div className="text-white font-medium">{model.final_loss.toFixed(4)}</div>
          </div>
        </div>
      </div>

      {/* Test Input */}
      <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
        <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
          <Sparkles className="w-5 h-5" />
          Test Your Model
        </h3>

        <div className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-2">
              {model.model_id.includes('distilbert') ? 'Input Text for Classification' : 'Input Prompt for Generation'}
            </label>
            <textarea
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder={model.model_id.includes('distilbert') 
                ? 'Enter text to classify...'
                : 'Enter a prompt to generate text...'
              }
              className="w-full p-4 bg-gray-900 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 min-h-[120px] resize-y"
            />
          </div>

          {!model.model_id.includes('distilbert') && (
            <div>
              <label className="block text-sm text-gray-400 mb-2">
                Max Length: {maxLength}
              </label>
              <input
                type="range"
                min="50"
                max="200"
                value={maxLength}
                onChange={(e) => setMaxLength(parseInt(e.target.value))}
                className="w-full"
              />
            </div>
          )}

          <div className="flex gap-3">
            <button
              onClick={handleTest}
              disabled={isTesting || !inputText.trim()}
              className={`
                flex items-center gap-2 px-6 py-3 rounded-lg font-semibold transition-all
                ${isTesting || !inputText.trim()
                  ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                  : 'bg-blue-500 hover:bg-blue-600 text-white'
                }
              `}
            >
              {isTesting ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  Testing...
                </>
              ) : (
                <>
                  <Send className="w-4 h-4" />
                  Test Model
                </>
              )}
            </button>

            <button
              onClick={handleReset}
              className="flex items-center gap-2 px-4 py-3 rounded-lg bg-gray-700 hover:bg-gray-600 text-white transition-colors"
            >
              <RotateCcw className="w-4 h-4" />
              Reset
            </button>
          </div>
        </div>
      </div>

      {/* Test Result */}
      {result && (
        <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
          <h3 className="text-lg font-bold text-white mb-4">Result</h3>

          {result.type === 'generation' && result.generated_text ? (
            <div className="bg-gray-900 p-4 rounded-lg">
              <div className="text-xs text-gray-400 mb-2">Input:</div>
              <div className="text-sm text-blue-400 mb-4">{result.input}</div>
              <div className="text-xs text-gray-400 mb-2">Generated:</div>
              <div className="text-sm text-green-400 whitespace-pre-wrap">{result.generated_text}</div>
            </div>
          ) : result.type === 'classification' && result.prediction ? (
            <div className="bg-gray-900 p-4 rounded-lg">
              <div className="text-xs text-gray-400 mb-2">Input:</div>
              <div className="text-sm text-blue-400 mb-4">{result.input}</div>
              <div className="text-xs text-gray-400 mb-2">Prediction:</div>
              <div className="text-sm text-green-400 font-semibold">{result.prediction}</div>
            </div>
          ) : null}
        </div>
      )}

      {/* Download Options */}
      <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
        <h3 className="text-lg font-bold text-white mb-4">Download Model</h3>
        <div className="grid gap-4 md:grid-cols-2">
          <button
            onClick={() => handleDownload(true)}
            disabled={isDownloading}
            className="flex items-center justify-center gap-2 px-6 py-4 bg-gradient-to-r from-green-500 to-emerald-600 hover:from-green-600 hover:to-emerald-700 text-white rounded-lg font-semibold transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isDownloading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                Downloading...
              </>
            ) : (
              <>
                <Download className="w-5 h-5" />
                <div className="text-left">
                  <div className="font-bold">Merged Model</div>
                  <div className="text-xs text-green-100">Complete model (ready to use)</div>
                </div>
              </>
            )}
          </button>

          <button
            onClick={() => handleDownload(false)}
            disabled={isDownloading}
            className="flex items-center justify-center gap-2 px-6 py-4 bg-gradient-to-r from-blue-500 to-cyan-600 hover:from-blue-600 hover:to-cyan-700 text-white rounded-lg font-semibold transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isDownloading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                Downloading...
              </>
            ) : (
              <>
                <Download className="w-5 h-5" />
                <div className="text-left">
                  <div className="font-bold">LoRA Adapters Only</div>
                  <div className="text-xs text-blue-100">Lightweight (~10MB)</div>
                </div>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Back Button */}
      <div className="flex justify-start">
        <button
          onClick={onBack}
          className="px-6 py-3 rounded-lg font-semibold bg-gray-700 hover:bg-gray-600 text-white transition-colors"
        >
          ← Back to Models
        </button>
      </div>
    </div>
  );
};
