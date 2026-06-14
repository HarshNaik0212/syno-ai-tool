"""
Training progress tracker for monitoring fine-tuning jobs.
"""
import asyncio
import time
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum
import threading
import json


class TrainingStatus(str, Enum):
    PENDING = "pending"
    DOWNLOADING_MODEL = "downloading_model"
    LOADING_DATASET = "loading_dataset"
    PREPROCESSING = "preprocessing"
    APPLYING_LORA = "applying_lora"
    TRAINING = "training"
    SAVING = "saving"
    MERGING_ADAPTER = "merging_adapter"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TrainingStep(str, Enum):
    INITIALIZE = "Initializing training environment"
    DOWNLOAD_MODEL = "Downloading model weights"
    LOAD_DATASET = "Loading and inspecting dataset"
    PREPROCESS_DATA = "Tokenizing and preprocessing data"
    APPLY_LORA = "Applying LoRA adapters"
    TRAIN_EPOCH = "Training epoch"
    SAVE_MODEL = "Saving fine-tuned model"
    MERGE_ADAPTER = "Merging LoRA adapters"
    COMPLETE = "Training complete"


class TrainingProgress:
    """Track progress of a training job."""
    
    def __init__(self, job_id: str, model_id: str, dataset_id: str):
        self.job_id = job_id
        self.model_id = model_id
        self.dataset_id = dataset_id
        self.status = TrainingStatus.PENDING
        self.current_step = ""
        self.progress_percent = 0.0
        self.current_epoch = 0
        self.total_epochs = 3
        self.current_loss = None
        self.total_steps = 0
        self.completed_steps = 0
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.error_message: Optional[str] = None
        self.logs: List[str] = []
        self.metrics: Dict[str, Any] = {}
        self._subscribers = []
        self._lock = threading.Lock()
    
    def update(
        self,
        status: Optional[TrainingStatus] = None,
        step: Optional[str] = None,
        progress: Optional[float] = None,
        epoch: Optional[int] = None,
        loss: Optional[float] = None,
        log: Optional[str] = None,
        error: Optional[str] = None
    ):
        """Update training progress."""
        with self._lock:
            if status:
                self.status = status
            if step:
                self.current_step = step
            if progress is not None:
                self.progress_percent = progress
            if epoch is not None:
                self.current_epoch = epoch
            if loss is not None:
                self.current_loss = loss
            if log:
                self.logs.append(log)
            if error:
                self.error_message = error
                self.status = TrainingStatus.FAILED
            
            # Auto-calculate progress if not explicitly set
            if progress is None:
                self._calculate_progress()
            
            # Notify subscribers
            self._notify_subscribers()
    
    def _calculate_progress(self):
        """Calculate overall progress percentage."""
        if self.status == TrainingStatus.PENDING:
            self.progress_percent = 0.0
        elif self.status == TrainingStatus.DOWNLOADING_MODEL:
            self.progress_percent = 10.0
        elif self.status == TrainingStatus.LOADING_DATASET:
            self.progress_percent = 20.0
        elif self.status == TrainingStatus.PREPROCESSING:
            self.progress_percent = 30.0
        elif self.status == TrainingStatus.APPLYING_LORA:
            self.progress_percent = 40.0
        elif self.status == TrainingStatus.TRAINING:
            # Training is 40% to 80% of total progress
            if self.total_epochs > 0:
                epoch_progress = (self.current_epoch / self.total_epochs) * 40.0
                self.progress_percent = 40.0 + epoch_progress
        elif self.status == TrainingStatus.SAVING:
            self.progress_percent = 85.0
        elif self.status == TrainingStatus.MERGING_ADAPTER:
            self.progress_percent = 90.0
        elif self.status == TrainingStatus.COMPLETED:
            self.progress_percent = 100.0
    
    def subscribe(self, callback):
        """Subscribe to progress updates."""
        self._subscribers.append(callback)
    
    def unsubscribe(self, callback):
        """Unsubscribe from progress updates."""
        if callback in self._subscribers:
            self._subscribers.remove(callback)
    
    def _notify_subscribers(self):
        """Notify all subscribers of progress update."""
        snapshot = self.to_dict()
        for callback in self._subscribers:
            try:
                callback(snapshot)
            except Exception as e:
                print(f"Error notifying subscriber: {e}")
    
    def start(self):
        """Mark training as started."""
        self.start_time = time.time()
        self.update(status=TrainingStatus.DOWNLOADING_MODEL, step="Starting training process")
    
    def complete(self, metrics: Optional[Dict[str, Any]] = None):
        """Mark training as completed."""
        self.end_time = time.time()
        self.metrics = metrics or {}
        self.update(
            status=TrainingStatus.COMPLETED,
            step="Training complete",
            progress=100.0,
            log=f"Training completed in {self.get_duration():.1f} seconds"
        )
    
    def fail(self, error: str):
        """Mark training as failed."""
        self.end_time = time.time()
        self.update(
            status=TrainingStatus.FAILED,
            error=error,
            log=f"Training failed: {error}"
        )
    
    def cancel(self):
        """Cancel training."""
        self.end_time = time.time()
        self.update(
            status=TrainingStatus.CANCELLED,
            log="Training cancelled by user"
        )
    
    def get_duration(self) -> float:
        """Get training duration in seconds."""
        if self.start_time is None:
            return 0.0
        end = self.end_time if self.end_time else time.time()
        return end - self.start_time
    
    def get_eta(self) -> Optional[float]:
        """Get estimated time remaining in seconds."""
        if self.progress_percent <= 0 or self.progress_percent >= 100:
            return None
        if self.start_time is None:
            return None
        
        elapsed = time.time() - self.start_time
        total_estimated = elapsed / (self.progress_percent / 100.0)
        remaining = total_estimated - elapsed
        return max(0, remaining)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "job_id": self.job_id,
            "model_id": self.model_id,
            "dataset_id": self.dataset_id,
            "status": self.status.value,
            "current_step": self.current_step,
            "progress_percent": round(self.progress_percent, 2),
            "current_epoch": self.current_epoch,
            "total_epochs": self.total_epochs,
            "current_loss": self.current_loss,
            "total_steps": self.total_steps,
            "completed_steps": self.completed_steps,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_seconds": self.get_duration(),
            "eta_seconds": self.get_eta(),
            "error_message": self.error_message,
            "logs": self.logs[-20:],  # Last 20 logs entries
            "metrics": self.metrics
        }
    
    def __repr__(self):
        return f"TrainingProgress(job_id={self.job_id}, status={self.status.value}, progress={self.progress_percent:.1f}%)"


class TrainingProgressManager:
    """Manage multiple training jobs."""
    
    def __init__(self):
        self._jobs: Dict[str, TrainingProgress] = {}
        self._lock = threading.Lock()
    
    def create_job(self, job_id: str, model_id: str, dataset_id: str) -> TrainingProgress:
        """Create a new training job."""
        with self._lock:
            if job_id in self._jobs:
                raise ValueError(f"Job {job_id} already exists")
            progress = TrainingProgress(job_id, model_id, dataset_id)
            self._jobs[job_id] = progress
            return progress
    
    def get_job(self, job_id: str) -> Optional[TrainingProgress]:
        """Get a training job by ID."""
        return self._jobs.get(job_id)
    
    def list_jobs(self) -> List[TrainingProgress]:
        """List all training jobs."""
        return list(self._jobs.values())
    
    def list_active_jobs(self) -> List[TrainingProgress]:
        """List only active (non-completed, non-failed) jobs."""
        active_statuses = {
            TrainingStatus.PENDING,
            TrainingStatus.DOWNLOADING_MODEL,
            TrainingStatus.LOADING_DATASET,
            TrainingStatus.PREPROCESSING,
            TrainingStatus.APPLYING_LORA,
            TrainingStatus.TRAINING,
            TrainingStatus.SAVING,
            TrainingStatus.MERGING_ADAPTER
        }
        return [job for job in self._jobs.values() if job.status in active_statuses]
    
    def remove_job(self, job_id: str):
        """Remove a training job."""
        with self._lock:
            if job_id in self._jobs:
                del self._jobs[job_id]


# Global instance
progress_manager = TrainingProgressManager()
