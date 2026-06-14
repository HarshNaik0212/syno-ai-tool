"""
Database Models
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON, Boolean, ForeignKey, Float, Text
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()


class Session(Base):
    """User session model."""
    __tablename__ = "sessions"
    
    id = Column(String, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = Column(String, nullable=True)  # For future auth
    is_active = Column(Boolean, default=True)
    
    # Relationships
    datasets = relationship("Dataset", back_populates="session", cascade="all, delete-orphan")
    operations = relationship("Operation", back_populates="session", cascade="all, delete-orphan")


class Dataset(Base):
    """Dataset model."""
    __tablename__ = "datasets"
    
    id = Column(String, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    original_path = Column(String, nullable=True)
    format = Column(String, default="csv")
    rows = Column(Integer, default=0)
    columns = Column(Integer, default=0)
    size_mb = Column(Float, default=0.0)
    is_synthetic = Column(Boolean, default=False)
    parent_dataset_id = Column(String, ForeignKey("datasets.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    metadata_json = Column(JSON, default=dict)
    
    # Relationships
    session = relationship("Session", back_populates="datasets")


class Operation(Base):
    """Operation history model for rollback support."""
    __tablename__ = "operations"
    
    id = Column(String, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    type = Column(String, nullable=False)  # clean, format, generate, augment, etc.
    command = Column(Text, nullable=False)
    status = Column(String, default="pending")  # pending, completed, failed
    input_dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False)
    output_dataset_id = Column(String, ForeignKey("datasets.id"), nullable=True)
    parameters = Column(JSON, default=dict)
    result_summary = Column(JSON, default=dict)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    session = relationship("Session", back_populates="operations")


class ModelRegistry(Base):
    """Trained model registry."""
    __tablename__ = "model_registry"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    model_type = Column(String, nullable=False)  # GAN, VAE, CTGAN, TVAE
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False)
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False)
    model_path = Column(String, nullable=False)
    config = Column(JSON, default=dict)
    metrics = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
