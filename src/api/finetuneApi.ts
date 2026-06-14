/**
 * API client for fine-tuning endpoints.
 */
import apiClient from './client';
import axios from 'axios';

// Create a separate axios instance for fine-tuning that doesn't show toast errors
// This prevents toast spam during normal loading states
const finetuneClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api/v1',
  timeout: 300000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Copy session ID interceptor
finetuneClient.interceptors.request.use(
  (config) => {
    const sessionId = localStorage.getItem('syno_session_id');
    if (sessionId && config.headers) {
      config.headers['X-Session-ID'] = sessionId;
    }
    return config;
  }
);

export interface ModelInfo {
  id: string;
  name: string;
  description: string;
  size_mb: number;
  type: 'text_generation' | 'text_classification';
  capabilities: string[];
  why_choose: string;
  recommended_datasets: string[];
  is_downloaded?: boolean;
  cached_size_mb?: number;
}

export interface DatasetInfo {
  id: string;
  name: string;
  description: string;
  size: string;
  size_bytes?: number;
  samples: number;
  task_type: string;
  compatible_models: string[];
  why_this_model: string;
  preview: any[];
  format_type: string;
  is_downloaded?: boolean;
  cached_size_bytes?: number;
  has_splits?: boolean;
  huggingface_id?: string;
}

export interface TrainingProgress {
  job_id: string;
  model_id: string;
  dataset_id: string;
  status: string;
  current_step: string;
  progress_percent: number;
  current_epoch: number;
  total_epochs: number;
  current_loss: number | null;
  logs: string[];
  metrics: any;
  eta_seconds: number | null;
  duration_seconds: number;
  error_message?: string;
}

export interface TrainingConfig {
  model_id: string;
  model_name: string;
  task_type: string;
  hyperparameters: Record<string, string>;
  raw_hyperparameters: Record<string, any>;
  estimated_time_minutes: number;
  code_template: string;
}

export interface CompletedModel {
  job_id: string;
  model_id: string;
  dataset_id: string;
  training_time: number;
  final_loss: number;
  created_at: number;
  status: string;
}

export interface TestResult {
  job_id: string;
  input: string;
  generated_text?: string;
  prediction?: string;
  type: 'generation' | 'classification';
}

const api = {
  // Models
  async getModels(): Promise<ModelInfo[]> {
    const response = await finetuneClient.get('/finetune/models');
    return response.data.models;
  },

  async getModelInfo(modelId: string): Promise<ModelInfo> {
    const response = await finetuneClient.get(`/finetune/models/${modelId}`);
    return response.data.model;
  },

  async downloadModelToCache(modelId: string): Promise<{ status: string; message: string }> {
    const response = await finetuneClient.post(`/finetune/models/${modelId}/download`);
    return response.data;
  },

  async getCompatibleDatasets(modelId: string): Promise<DatasetInfo[]> {
    const response = await finetuneClient.get(`/finetune/models/${modelId}/datasets`);
    return response.data.datasets;
  },

  // Datasets
  async getDatasets(): Promise<DatasetInfo[]> {
    const response = await finetuneClient.get('/finetune/datasets');
    return response.data.datasets;
  },

  async getDatasetInfo(datasetId: string): Promise<DatasetInfo> {
    const response = await finetuneClient.get(`/finetune/datasets/${datasetId}`);
    return response.data.dataset;
  },

  async getDatasetPreview(datasetId: string, limit: number = 50, split: string = 'train'): Promise<{
    preview: any[];
    available_splits: string[];
    current_split: string;
    total_samples: number;
    split_counts: Record<string, number>;
    format_type: string;
  }> {
    const response = await finetuneClient.get(`/finetune/datasets/${datasetId}/preview`, {
      params: { limit, split }
    });
    return response.data;
  },

  async downloadDataset(datasetId: string): Promise<{ status: string; message: string }> {
    const response = await finetuneClient.post(`/finetune/datasets/${datasetId}/download`);
    return response.data;
  },

  // Training Configuration
  async getTrainingConfig(modelId: string): Promise<TrainingConfig> {
    const response = await finetuneClient.get(`/finetune/config/${modelId}`);
    return response.data;
  },

  // Training Jobs
  async startTraining(modelId: string, datasetId: string): Promise<{ job_id: string; status: string }> {
    const response = await finetuneClient.post('/finetune/train', {
      model_id: modelId,
      dataset_id: datasetId
    });
    return response.data;
  },

  async getTrainingProgress(jobId: string): Promise<TrainingProgress> {
    const response = await finetuneClient.get(`/finetune/jobs/${jobId}`);
    return response.data;
  },

  async cancelTraining(jobId: string): Promise<void> {
    await finetuneClient.post(`/finetune/jobs/${jobId}/cancel`);
  },

  async getCompletedModels(): Promise<CompletedModel[]> {
    const response = await finetuneClient.get('/finetune/models/completed');
    return response.data.models;
  },

  async deleteModel(jobId: string): Promise<void> {
    await finetuneClient.delete(`/finetune/models/${jobId}`);
  },

  // Model Download & Testing
  async downloadModel(jobId: string, merged: boolean = false): Promise<Blob> {
    const response = await finetuneClient.get(`/finetune/download/${jobId}`, {
      params: { merged },
      responseType: 'blob'
    });
    return response.data;
  },

  async testModel(jobId: string, inputText: string, maxLength: number = 100): Promise<TestResult> {
    const response = await finetuneClient.post(`/finetune/test/${jobId}`, {
      input_text: inputText,
      max_length: maxLength
    });
    return response.data;
  },

  async chatWithModel(
    jobId: string,
    message: string,
    maxLength: number = 200,
    conversationHistory?: Array<{ role: string; content: string }>
  ): Promise<{ response: string; type: string; confidence?: number }> {
    const response = await finetuneClient.post(`/finetune/chat/${jobId}`, {
      message: message,
      max_length: maxLength,
      conversation_history: conversationHistory
    });
    return response.data;
  }
};

export default api;
