"""
API Routes
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query, Body
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
import os
import pandas as pd
from datetime import datetime

from app.models.database import db
from app.models import Session, Dataset, Operation
from app.engine import session_manager, operation_executor
from app.nlp import intent_parser
from app.io import data_manager
from app.profiling import data_profiler
from app.validation import data_validator
from app.utils import logger, generate_file_id
from app.config import settings
from app.api.finetuning_routes import finetuning_router

router = APIRouter()


# Dependency to get DB session
async def get_db() -> AsyncSession:
    async for session in db.get_session():
        yield session


@router.get("/sessions")
async def list_sessions(db: AsyncSession = Depends(get_db)):
    """List all sessions with their datasets and message counts."""
    from sqlalchemy import select, func
    from app.models.db_models import Session as SessionModel, Dataset as DatasetModel, Operation as OperationModel

    # Get all sessions
    result = await db.execute(
        select(SessionModel).order_by(SessionModel.created_at.desc()).limit(50)
    )
    sessions = result.scalars().all()

    session_list = []
    for session in sessions:
        # Count datasets for this session
        ds_result = await db.execute(
            select(func.count(DatasetModel.id)).where(DatasetModel.session_id == session.id)
        )
        dataset_count = ds_result.scalar() or 0

        # Count operations/messages for this session
        op_result = await db.execute(
            select(func.count(OperationModel.id)).where(OperationModel.session_id == session.id)
        )
        operation_count = op_result.scalar() or 0

        session_list.append({
            "id": session.id,
            "created_at": session.created_at.isoformat(),
            "is_active": session.is_active,
            "dataset_count": dataset_count,
            "operation_count": operation_count,
        })

    return {"sessions": session_list, "total": len(session_list)}


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a session and all its associated datasets and operations."""
    from sqlalchemy import select, delete
    from app.models.db_models import Session as SessionModel, Dataset as DatasetModel, Operation as OperationModel
    import os
    import shutil

    # Verify session exists
    session_result = await db.execute(
        select(SessionModel).where(SessionModel.id == session_id)
    )
    session = session_result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Get all datasets for this session
    datasets_result = await db.execute(
        select(DatasetModel).where(DatasetModel.session_id == session_id)
    )
    datasets = datasets_result.scalars().all()

    # Delete dataset files from disk
    for dataset in datasets:
        if dataset.file_path and os.path.exists(dataset.file_path):
            try:
                os.remove(dataset.file_path)
                logger.info(f"Deleted dataset file: {dataset.file_path}")
            except OSError as e:
                logger.warning(f"Failed to delete file {dataset.file_path}: {e}")

    # Also delete session storage directory if exists
    storage_dir = os.path.join("storage", session_id)
    if os.path.exists(storage_dir):
        try:
            shutil.rmtree(storage_dir)
            logger.info(f"Deleted session storage: {storage_dir}")
        except OSError as e:
            logger.warning(f"Failed to delete storage dir {storage_dir}: {e}")

    # Delete operations first
    await db.execute(delete(OperationModel).where(OperationModel.session_id == session_id))

    # Delete datasets
    await db.execute(delete(DatasetModel).where(DatasetModel.session_id == session_id))

    # Delete session
    await db.execute(delete(SessionModel).where(SessionModel.id == session_id))

    await db.commit()

    # Clean up in-memory data
    session_manager._clean_session_dataframes(session_id)

    logger.info(f"Deleted session {session_id} with {len(datasets)} datasets")

    return {"message": f"Deleted session and {len(datasets)} datasets successfully"}


@router.post("/session/create")
async def create_session(db: AsyncSession = Depends(get_db)):
    """Create a new session."""
    session = await session_manager.create_session(db)
    return {
        "session_id": session.id,
        "created_at": session.created_at.isoformat(),
        "message": "Session created successfully",
    }


@router.get("/session/{session_id}")
async def get_session_info(session_id: str, db: AsyncSession = Depends(get_db)):
    """Get session information."""
    session = await session_manager.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session_data = session_manager.get_session_data(session_id)
    datasets = session.datasets
    
    return {
        "session_id": session.id,
        "is_active": session.is_active,
        "created_at": session.created_at.isoformat(),
        "datasets": [
            {
                "id": ds.id,
                "name": ds.name,
                "rows": ds.rows,
                "columns": ds.columns,
                "is_synthetic": ds.is_synthetic,
            }
            for ds in datasets
        ],
        "session_data": session_data,
    }


@router.post("/upload")
async def upload_files(
    files: List[UploadFile] = File(...),
    session_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload one or more files."""
    # Verify session exists
    session = await session_manager.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Read file contents
    file_contents = []
    for file in files:
        content = await file.read()
        file_contents.append((file.filename, content))
    
    # Upload files
    uploaded = await data_manager.upload_files(file_contents, session_id)
    
    # Create dataset records
    datasets = []
    for file_meta in uploaded:
        dataset = Dataset(
            id=file_meta["file_id"],
            session_id=session_id,
            name=file_meta["original_name"],
            file_path=file_meta["file_path"],
            format=file_meta["format"],
            rows=file_meta["rows"],
            columns=file_meta["columns"],
            size_mb=file_meta["size_bytes"] / (1024 * 1024),
            metadata_json={"columns": file_meta["column_names"]},
        )
        db.add(dataset)
        datasets.append(dataset)
    
    await db.commit()
    
    # Set first dataset as current
    if datasets:
        session_manager.set_current_dataset(session_id, datasets[0].id)
        # Store DataFrame in memory
        df = await data_manager.load_file(datasets[0].file_path)
        session_manager.store_dataframe(session_id, datasets[0].id, df)
    
    return {
        "message": f"Uploaded {len(uploaded)} files",
        "files": uploaded,
        "current_dataset": datasets[0].id if datasets else None,
    }


@router.post("/chat")
async def chat(
    message: str = Body(..., embed=True),
    session_id: str = Query(...),
    message_type: Optional[str] = Body(None),
    context: Optional[Dict[str, Any]] = Body(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Send a chat command to process data or ask questions.

    Examples:
    - "clean this dataset"
    - "remove nulls and duplicates"
    - "generate 1000 synthetic rows"
    - "show me summary statistics"
    - "what is CTGAN?"
    - "save as parquet"
    """
    # Verify session
    session = await session_manager.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Get current dataset
    current_dataset_id = session_manager.get_current_dataset_id(session_id)
    has_dataset = current_dataset_id is not None

    # Get DataFrame if dataset exists
    df = None
    if has_dataset:
        df = session_manager.get_dataframe(session_id, current_dataset_id)
        if df is None:
            # Reload from file
            dataset = await db.get(Dataset, current_dataset_id)
            if dataset:
                try:
                    df = await data_manager.load_file(dataset.file_path)
                    session_manager.store_dataframe(session_id, current_dataset_id, df)
                except Exception as e:
                    logger.error(f"Failed to reload DataFrame: {e}")
                    df = None

    # Parse intent using Groq WITH context
    # Build context from recent messages and operation history
    context = {
        "has_dataset": has_dataset,
        "dataset_id": current_dataset_id,
        "dataset_shape": {"rows": len(df), "columns": len(df.columns)} if df is not None else None,
    }
    
    # Get recent operation history for context
    from sqlalchemy import select
    from app.models import Operation as OperationModel
    result = await db.execute(
        select(OperationModel)
        .where(OperationModel.session_id == session_id)
        .order_by(OperationModel.created_at.desc())
        .limit(5)
    )
    recent_ops = result.scalars().all()
    context["recent_operations"] = [
        {"type": op.type, "summary": op.result_summary}
        for op in recent_ops
    ]
    
    parsed = intent_parser.parse(message, context)
    intent = parsed.get("intent", "unknown")
    params = parsed.get("parameters", {})
    confidence = parsed.get("confidence", 0)

    logger.info(f"Parsed intent: {intent} with confidence: {confidence}, params: {params}")

    # Determine if this is a data operation or conversational query
    # Low confidence, no dataset, or no DataFrame = conversational
    # These intents should always route to conversational AI, not data operations
    conversational_intents = {"unknown", "help", "unsuitable_dataset", "question", "advice", "recommend", "upload_data"}
    is_conversational = confidence < 0.6 or intent in conversational_intents or df is None

    response = {
        "intent": intent,
        "confidence": confidence,
        "type": "conversation" if is_conversational else "operation"
    }

    # Handle different intents
    if intent == "unknown" or is_conversational:
        # Natural conversational response
        if df is None and intent not in ("unknown", "help"):
            response["response"] = (
                f"I see you want to **{intent.replace('_', ' ')}**, but I don't have your dataset loaded in memory. "
                f"Please **upload your file again** (CSV, Excel, or Parquet) and I'll be happy to help with that operation!"
            )
        else:
            response["response"] = _generate_conversational_response(message, has_dataset and df is not None, intent, df)
        response["action"] = "conversation"
        response["type"] = "conversation"
    
    elif intent == "profile_data":
        profile = data_profiler.get_summary_stats(df)
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }
        response["response"] = f"Dataset has {profile['rows']} rows and {profile['columns']} columns."
        response["stats"] = profile
        response["action"] = "show_profile"
        response["operation_result"] = {
            "operation_type": "profile_data",
            "summary": f"Analyzed dataset: {profile['rows']} rows × {profile['columns']} columns",
            "before_stats": before_stats,
            "after_stats": before_stats,
            "parameters": {}
        }
    
    elif intent == "clean_data":
        # Execute cleaning
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }
        
        result_df, summary = await operation_executor.execute(
            db, session_id, "clean_data", df, params, current_dataset_id
        )

        # Create new dataset
        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "cleaned", current_dataset_id
        )

        # Record operation
        await session_manager.add_operation(
            db, session_id, "clean_data", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        response["response"] = f"Cleaned data: removed {summary.get('rows_removed', 0)} rows."
        response["summary"] = summary
        response["new_dataset"] = new_dataset.id
        response["action"] = "clean_complete"
        response["operation_result"] = {
            "operation_type": "clean_data",
            "summary": summary.get("description", f"Removed {summary.get('rows_removed', 0)} rows with issues"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }
    
    elif intent == "generate_synthetic":
        num_rows = params.get("num_rows", 1000)
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }
        
        result_df, model_info = await operation_executor.execute(
            db, session_id, "generate_synthetic", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "synthetic", current_dataset_id, is_synthetic=True
        )

        await session_manager.add_operation(
            db, session_id, "generate_synthetic", message,
            current_dataset_id, new_dataset.id, params, model_info
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        response["response"] = f"Generated {num_rows} synthetic rows."
        response["model_info"] = model_info
        response["new_dataset"] = new_dataset.id
        response["action"] = "generate_complete"
        response["operation_result"] = {
            "operation_type": "generate_synthetic",
            "summary": f"Generated {num_rows} synthetic rows using {model_info.get('model_type', 'CTGAN')}",
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": {**params, "model_info": model_info}
        }
    
    elif intent == "augment_data":
        result_df, summary = await operation_executor.execute(
            db, session_id, "augment_data", df, params, current_dataset_id
        )
        
        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "augmented", current_dataset_id
        )
        
        await session_manager.add_operation(
            db, session_id, "augment_data", message,
            current_dataset_id, new_dataset.id, params, summary
        )
        
        response["response"] = f"Augmented data: now has {len(result_df)} rows."
        response["summary"] = summary
        response["new_dataset"] = new_dataset.id
        response["action"] = "augment_complete"
    
    elif intent == "format_data":
        result_df, summary = await operation_executor.execute(
            db, session_id, "format_data", df, params, current_dataset_id
        )
        
        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "formatted", current_dataset_id
        )
        
        await session_manager.add_operation(
            db, session_id, "format_data", message,
            current_dataset_id, new_dataset.id, params, summary
        )
        
        response["response"] = f"Formatted data. Columns: {summary.get('final_columns', [])}"
        response["summary"] = summary
        response["new_dataset"] = new_dataset.id
        response["action"] = "format_complete"
    
    elif intent == "anonymize":
        result_df, summary = await operation_executor.execute(
            db, session_id, "anonymize", df, params, current_dataset_id
        )
        
        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "anonymized", current_dataset_id
        )
        
        await session_manager.add_operation(
            db, session_id, "anonymize", message,
            current_dataset_id, new_dataset.id, params, summary
        )
        
        response["response"] = f"Anonymized {len(summary.get('anonymized_columns', []))} columns."
        response["summary"] = summary
        response["action"] = "anonymize_complete"
    
    elif intent == "export_data" or intent == "save":
        format_type = params.get("format", "csv")
        file_id, file_path = await data_manager.save_file(df, format=format_type, session_id=session_id)

        response["response"] = f"Saved as {format_type}."
        response["file_id"] = file_id
        response["file_path"] = file_path
        response["action"] = "export_complete"

    elif intent == "create_row":
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        result_df, summary = await operation_executor.execute(
            db, session_id, "create_row", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "modified", current_dataset_id
        )

        await session_manager.add_operation(
            db, session_id, "create_row", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        response["response"] = f"Added new row successfully. Dataset now has {len(result_df)} rows."
        response["new_dataset"] = new_dataset.id
        response["operation_result"] = {
            "operation_type": "create_row",
            "summary": summary.get("description", "Added 1 row"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }

    elif intent == "update_row":
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        result_df, summary = await operation_executor.execute(
            db, session_id, "update_row", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "modified", current_dataset_id
        )

        await session_manager.add_operation(
            db, session_id, "update_row", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        response["response"] = f"Updated {summary.get('rows_updated', 0)} row(s) successfully."
        response["new_dataset"] = new_dataset.id
        response["operation_result"] = {
            "operation_type": "update_row",
            "summary": summary.get("description", f"Updated {summary.get('rows_updated', 0)} rows"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }

    elif intent == "delete_row":
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        result_df, summary = await operation_executor.execute(
            db, session_id, "delete_row", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "modified", current_dataset_id
        )

        await session_manager.add_operation(
            db, session_id, "delete_row", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        response["response"] = f"Deleted {summary.get('rows_deleted', 0)} row(s). Dataset now has {len(result_df)} rows."
        response["new_dataset"] = new_dataset.id
        response["operation_result"] = {
            "operation_type": "delete_row",
            "summary": summary.get("description", f"Deleted {summary.get('rows_deleted', 0)} rows"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }

    elif intent == "drop_column":
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        result_df, summary = await operation_executor.execute(
            db, session_id, "drop_column", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "modified", current_dataset_id
        )

        await session_manager.add_operation(
            db, session_id, "drop_column", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        response["response"] = f"Dropped column(s): {', '.join(summary.get('columns_dropped', []))}. Dataset now has {len(result_df.columns)} columns."
        response["new_dataset"] = new_dataset.id
        response["operation_result"] = {
            "operation_type": "drop_column",
            "summary": summary.get("description", f"Dropped {len(summary.get('columns_dropped', []))} columns"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }

    elif intent == "add_column":
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        result_df, summary = await operation_executor.execute(
            db, session_id, "add_column", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "modified", current_dataset_id
        )

        await session_manager.add_operation(
            db, session_id, "add_column", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        response["response"] = f"Added column '{summary.get('column_name', '')}' successfully. Dataset now has {len(result_df.columns)} columns."
        response["new_dataset"] = new_dataset.id
        response["operation_result"] = {
            "operation_type": "add_column",
            "summary": summary.get("description", f"Added column {summary.get('column_name', '')}"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }

    elif intent == "show_stats":
        # Generate comprehensive statistics and charts
        from app.profiling import DataProfiler
        import base64
        import io
        import matplotlib
        matplotlib.use('Agg')  # Non-interactive backend
        import matplotlib.pyplot as plt
        import seaborn as sns
        import numpy as np

        profiler = DataProfiler()
        profile = profiler.profile(df)

        # Helper to convert numpy types to Python native types
        def convert_numpy(obj):
            if isinstance(obj, (np.integer,)):
                return int(obj)
            elif isinstance(obj, (np.floating,)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_numpy(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [convert_numpy(item) for item in obj]
            return obj

        before_stats = {
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "size_mb": round(float(df.memory_usage(deep=True).sum()) / (1024 * 1024), 2)
        }

        # Generate multiple charts
        charts = []
        
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

        # 1. Histogram for first numeric column
        if numeric_cols:
            fig, ax = plt.subplots(figsize=(8, 5))
            df[numeric_cols[0]].hist(bins=30, ax=ax, color='#58A6FF', edgecolor='black', alpha=0.7)
            ax.set_title(f'Distribution of {numeric_cols[0]}', fontsize=14, fontweight='bold')
            ax.set_xlabel(numeric_cols[0])
            ax.set_ylabel('Count')
            plt.tight_layout()
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            charts.append({
                "type": "histogram",
                "title": f"Distribution of {numeric_cols[0]}",
                "column": numeric_cols[0],
                "image_base64": img_base64
            })
            plt.close()

        # 2. Bar chart for first categorical column
        if categorical_cols:
            fig, ax = plt.subplots(figsize=(8, 5))
            value_counts = df[categorical_cols[0]].value_counts().head(10)
            value_counts.plot(kind='bar', ax=ax, color='#3FB950', edgecolor='black')
            ax.set_title(f'Top 10 {categorical_cols[0]} Values', fontsize=14, fontweight='bold')
            ax.set_xlabel(categorical_cols[0])
            ax.set_ylabel('Count')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            charts.append({
                "type": "bar",
                "title": f"Top 10 {categorical_cols[0]} Values",
                "column": categorical_cols[0],
                "image_base64": img_base64
            })
            plt.close()

        # 3. Correlation heatmap (if 2+ numeric columns)
        if len(numeric_cols) >= 2:
            fig, ax = plt.subplots(figsize=(10, 8))
            corr_matrix = df[numeric_cols].corr()
            sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, ax=ax, 
                       fmt='.2f', linewidths=0.5, square=True)
            ax.set_title('Correlation Matrix', fontsize=14, fontweight='bold')
            plt.tight_layout()
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            charts.append({
                "type": "heatmap",
                "title": "Correlation Matrix",
                "image_base64": img_base64
            })
            plt.close()

        # 4. Box plot for numeric columns
        if len(numeric_cols) >= 2:
            fig, ax = plt.subplots(figsize=(10, 6))
            df[numeric_cols[:5]].boxplot(ax=ax)
            ax.set_title('Box Plot of Numeric Columns', fontsize=14, fontweight='bold')
            ax.set_ylabel('Value')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            charts.append({
                "type": "boxplot",
                "title": "Box Plot of Numeric Columns",
                "image_base64": img_base64
            })
            plt.close()

        # Convert all numpy types in profile to native Python types
        profile = convert_numpy(profile)

        response["response"] = f"Here are the statistics for your dataset ({len(df)} rows, {len(df.columns)} columns). I've generated {len(charts)} charts for you."
        response["stats"] = profile
        response["charts"] = charts
        response["chart_count"] = len(charts)
        response["action"] = "show_stats_complete"
        response["operation_result"] = {
            "operation_type": "show_stats",
            "summary": f"Generated {len(charts)} charts and statistics",
            "before_stats": before_stats,
            "after_stats": before_stats,
            "result_file_id": current_dataset_id,
            "parameters": {"charts_generated": len(charts)}
        }

    elif intent == "slice_data":
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        result_df, summary = await operation_executor.execute(
            db, session_id, "slice_data", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "sliced", current_dataset_id
        )

        await session_manager.add_operation(
            db, session_id, "slice_data", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        action_text = summary.get("action", "sliced").replace("_", " ")
        response["response"] = f"{action_text.replace('drop', 'Dropped').replace('first', 'first').replace('last', 'last').replace('n', 'N')} rows. Dataset now has {len(result_df)} rows (removed {summary.get('rows_removed', 0)} rows)."
        response["new_dataset"] = new_dataset.id
        response["operation_result"] = {
            "operation_type": "slice_data",
            "summary": summary.get("description", f"Sliced dataset: {summary.get('action', 'unknown')}"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }

    elif intent == "filter_data":
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        result_df, summary = await operation_executor.execute(
            db, session_id, "filter_data", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "filtered", current_dataset_id
        )

        await session_manager.add_operation(
            db, session_id, "filter_data", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        response["response"] = f"Filtered dataset: {summary.get('rows_before', 0)} → {summary.get('rows_after', 0)} rows (removed {summary.get('rows_filtered', 0)} rows where {summary.get('column', '')} {summary.get('operator', '')} {summary.get('value', '')})."
        response["new_dataset"] = new_dataset.id
        response["operation_result"] = {
            "operation_type": "filter_data",
            "summary": summary.get("description", f"Filtered by {summary.get('column', '')}"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }

    elif intent == "sort_data":
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        result_df, summary = await operation_executor.execute(
            db, session_id, "sort_data", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "sorted", current_dataset_id
        )

        await session_manager.add_operation(
            db, session_id, "sort_data", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        order = "ascending" if summary.get("ascending", True) else "descending"
        response["response"] = f"Sorted dataset by {summary.get('column', '')} ({order})."
        response["new_dataset"] = new_dataset.id
        response["operation_result"] = {
            "operation_type": "sort_data",
            "summary": summary.get("description", f"Sorted by {summary.get('column', '')}"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }

    elif intent == "group_data":
        before_stats = {
            "rows": len(df),
            "columns": len(df.columns),
            "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        result_df, summary = await operation_executor.execute(
            db, session_id, "group_data", df, params, current_dataset_id
        )

        new_dataset = await _create_result_dataset(
            db, session_id, result_df, "grouped", current_dataset_id
        )

        await session_manager.add_operation(
            db, session_id, "group_data", message,
            current_dataset_id, new_dataset.id, params, summary
        )

        after_stats = {
            "rows": len(result_df),
            "columns": len(result_df.columns),
            "size_mb": round(result_df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
        }

        agg_text = summary.get("agg_func", "count")
        response["response"] = f"Grouped by {summary.get('group_column', '')} with {agg_text} aggregation. Result: {summary.get('unique_groups', 0)} groups."
        response["new_dataset"] = new_dataset.id
        response["operation_result"] = {
            "operation_type": "group_data",
            "summary": summary.get("description", f"Grouped by {summary.get('group_column', '')}"),
            "before_stats": before_stats,
            "after_stats": after_stats,
            "result_file_id": new_dataset.id,
            "parameters": params
        }

    elif intent == "validate_data":
        result_df, summary = await operation_executor.execute(
            db, session_id, "validate_data", df, params, current_dataset_id
        )

        quality_score = summary.get("quality_score", 0)
        total_nulls = summary.get("total_nulls", 0)
        duplicates = summary.get("duplicate_rows", 0)
        recommendations = summary.get("recommendations", [])
        
        # Build validation response
        validation_parts = [f"**Data Quality Score: {quality_score}/100**"]
        validation_parts.append(f"\n- **Rows:** {summary.get('total_rows', 0)}")
        validation_parts.append(f"- **Columns:** {summary.get('total_columns', 0)}")
        validation_parts.append(f"- **Null Values:** {total_nulls}")
        validation_parts.append(f"- **Duplicate Rows:** {duplicates}")
        
        if recommendations:
            validation_parts.append("\n**Recommendations:**")
            for rec in recommendations:
                validation_parts.append(f"\n- {rec}")
        
        response["response"] = "\n".join(validation_parts)
        response["stats"] = summary
        response["action"] = "validation_complete"
        response["operation_result"] = {
            "operation_type": "validate_data",
            "summary": f"Data quality score: {quality_score}/100",
            "before_stats": {
                "rows": len(df),
                "columns": len(df.columns),
                "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
            },
            "after_stats": {
                "rows": len(df),
                "columns": len(df.columns),
                "size_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
            },
            "result_file_id": current_dataset_id,
            "parameters": {"quality_score": quality_score}
        }

    elif intent == "undo":
        # Get last operation
        last_op = await session_manager.get_last_operation(db, session_id)
        if last_op and last_op.input_dataset_id:
            # Restore previous dataset
            session_manager.set_current_dataset(session_id, last_op.input_dataset_id)
            response["response"] = "Undone last operation."
            response["restored_dataset"] = last_op.input_dataset_id
            response["action"] = "undo_complete"
        else:
            response["response"] = "Nothing to undo."
            response["action"] = "undo_nothing"
    
    else:
        response["response"] = f"Intent '{intent}' recognized but not yet implemented."
    
    # Add response to session history
    session_manager.add_response_message(session_id, {"role": "assistant", "content": response.get("response")})
    
    return response


def _generate_conversational_response(message: str, has_dataset: bool, intent: str, df: pd.DataFrame = None) -> str:
    """Generate a natural conversational response using Groq LLM."""
    try:
        from groq import Groq
        from app.config import settings
        
        if not settings.GROQ_API_KEY:
            # Fallback responses
            return _get_fallback_response(message, has_dataset)
        
        client = Groq(api_key=settings.GROQ_API_KEY)
        
        system_prompt = """You are Syno AI, a helpful data assistant. You help users work with datasets,
perform data cleaning, generate synthetic data, and answer data science questions.

**Capabilities you can help with:**
- Data cleaning (remove nulls, duplicates, outliers)
- CRUD operations (add/update/delete rows, add/drop columns)
- Data slicing (drop first/last N rows, get top/bottom N)
- Filtering (filter by conditions like age > 30)
- Sorting (sort by columns ascending/descending)
- Grouping (group by and aggregate: count, sum, mean, min, max)
- Data validation (quality checks, format validation)
- Synthetic data generation (CTGAN, TVAE, Gaussian)
- Statistics and visualization (histograms, bar charts, heatmaps, box plots)
- ML model recommendations
- Dataset format validation
- Export and save operations

Be concise, friendly, and professional. Use markdown formatting when helpful.

If user asks about ML/training:
- Ask about their dataset size, features, and target variable
- Recommend appropriate models based on data type (tabular, text, images)
- Suggest preprocessing steps (cleaning, encoding, scaling)
- Mention train/test splits, cross-validation
- Warn about common pitfalls (data leakage, overfitting)

If user asks about dataset format:
- Check if dataset has proper headers
- Verify data types are consistent
- Look for missing values, duplicates
- Suggest improvements

Keep responses under 150 words unless the user asks for detailed explanations."""

        user_context = f"User message: {message}"
        if has_dataset and df is not None:
            user_context += f"\n\n(Context: User has a dataset loaded with {len(df)} rows and {len(df.columns)} columns)"
            user_context += f"\nColumns: {', '.join(df.columns.tolist())}"
            user_context += f"\nData types: {', '.join([f'{col}: {dtype}' for col, dtype in df.dtypes.items()])}"
        else:
            user_context += "\n\n(Context: User has NOT uploaded a dataset yet)"

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_context}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        logger.warning(f"Groq LLM failed, using fallback: {e}")
        return _get_fallback_response(message, has_dataset)


def _get_fallback_response(message: str, has_dataset: bool) -> str:
    """Provide fallback conversational responses when LLM is unavailable."""
    message_lower = message.lower()

    # Greeting
    if any(greeting in message_lower for greeting in ["hello", "hi", "hey", "good morning", "good afternoon"]):
        if has_dataset:
            return "Hello! 👋 I'm ready to help you work with your dataset. I can clean data, generate synthetic data, format columns, filter, sort, group, validate, or answer any questions about your data. What would you like to do?"
        else:
            return "Hello! 👋 I'm Syno AI, your data assistant. To get started, upload a dataset (CSV, Excel, or Parquet), and I'll help you clean it, analyze it, generate synthetic data, or answer any questions!"

    # ML/Training questions
    if any(phrase in message_lower for phrase in ["train", "machine learning", "ml model", "which model", "what model", "predict", "classification", "regression"]):
        if has_dataset:
            return """Great question! For ML with your dataset, I recommend:

**For Tabular Data:**
- **Classification**: Random Forest, XGBoost, LightGBM
- **Regression**: Linear Regression, Gradient Boosting
- **Clustering**: K-Means, DBSCAN

**Before training:**
1. Clean the data (remove nulls, outliers)
2. Encode categorical columns
3. Scale numeric features
4. Split into train/test sets (80/20)

Want me to help clean or validate your dataset first?"""
        else:
            return """For ML recommendations, I need to know:
1. What's your goal? (classification, regression, clustering)
2. What's your target variable?
3. How much data do you have?

Upload your dataset and I'll give specific model recommendations based on your data!"""

    # Format validation questions
    if any(phrase in message_lower for phrase in ["correct format", "is this right", "proper format", "good shape", "ready for"]):
        if has_dataset:
            return "To check if your dataset is in the correct format, say **'validate this dataset'** or **'check data quality'**. I'll analyze nulls, duplicates, data types, outliers, and give you a quality score with recommendations!"
        else:
            return "Upload your dataset first and I'll validate the format for you! I check for proper headers, data types, missing values, duplicates, and give you a quality score."

    # Help
    if "help" in message_lower or "what can you do" in message_lower or "how do i" in message_lower:
        return """I can help you with:

**Data Operations:**
- **Clean**: Remove nulls, duplicates, outliers
- **CRUD**: Add/update/delete rows, add/drop columns
- **Slice**: Drop first/last N rows, get top/bottom N
- **Filter**: Filter by conditions (e.g., "where age > 30")
- **Sort**: Sort by columns ascending/descending
- **Group**: Group by and aggregate (count, sum, mean, min, max)
- **Validate**: Check data quality and format

**Analysis:**
- **Statistics**: Show summary stats with charts
- **Synthetic Data**: Generate realistic fake data (CTGAN/TVAE)
- **Export**: Save as CSV, Parquet, Excel

**Questions:**
- ML model recommendations
- Dataset format validation
- Data science advice

Just ask naturally! For example:
- "Drop first 100 rows"
- "Filter where price > 500"
- "Sort by date descending"
- "Validate this dataset"
- "Which ML model should I use?" """

    # CTGAN/TVAE questions
    if "ctgan" in message_lower or "tvae" in message_lower:
        return """**CTGAN** (Conditional Tabular GAN) and **TVAE** (Tabular Variational Autoencoder) are AI models for generating synthetic tabular data:

**CTGAN:**
- Uses adversarial training (Generator vs Discriminator)
- Better for complex distributions and mixed data types
- Higher quality synthetic data
- Takes longer to train

**TVAE:**
- Uses variational autoencoders
- Faster training, more stable
- May not capture complex patterns as well

**Recommendation:** Use CTGAN for high-quality synthetic data when you have time, or TVAE for quick generation."""

    # Data cleaning questions
    if "clean" in message_lower or "null" in message_lower or "missing" in message_lower:
        if has_dataset:
            return "I can clean your dataset by removing null values, duplicate rows, and outliers. Just say 'clean this dataset' and I'll get started! I'll show you before/after statistics so you can see exactly what changed."
        else:
            return "Data cleaning involves removing null values, duplicates, and outliers. Upload your dataset first, and I'll analyze it for common issues, then clean it with specific instructions you provide!"

    # Upload encouragement
    if not has_dataset:
        return "I'd love to help! First, please upload a dataset (CSV, Excel, or Parquet format). Once uploaded, I can analyze it, clean it, generate synthetic data, filter, sort, group, validate, or answer any questions about working with your data."

    # Default
    return "I'm here to help with your data needs! Could you provide more details about what you'd like to accomplish? If you have a specific dataset operation in mind, feel free to ask, or upload a file to get started."


async def _create_result_dataset(
    db: AsyncSession,
    session_id: str,
    df: pd.DataFrame,
    suffix: str,
    parent_id: str,
    is_synthetic: bool = False,
) -> Dataset:
    """Create a dataset from operation result."""
    import pandas as pd
    
    dataset_id = generate_file_id()
    
    # Save DataFrame
    file_id, file_path = await data_manager.save_file(
        df,
        filename=f"{dataset_id}_{suffix}",
        format="parquet",
        session_id=session_id,
    )
    
    # Create dataset record
    dataset = Dataset(
        id=dataset_id,
        session_id=session_id,
        name=f"{suffix}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
        file_path=file_path,
        format="parquet",
        rows=len(df),
        columns=len(df.columns),
        is_synthetic=is_synthetic,
        parent_dataset_id=parent_id,
        metadata_json={"columns": list(df.columns)},
    )
    
    db.add(dataset)
    await db.commit()
    await db.refresh(dataset)
    
    # Store DataFrame in memory
    session_manager.store_dataframe(session_id, dataset_id, df)
    session_manager.set_current_dataset(session_id, dataset_id)
    
    return dataset


@router.get("/download/{file_id}")
async def download_file(file_id: str, session_id: str = Query(...)):
    """Download a file."""
    file_path = str(data_manager.storage_path / session_id / f"{file_id}*")
    
    # Find file
    import glob
    files = glob.glob(file_path)
    
    if not files:
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        files[0],
        media_type="application/octet-stream",
        filename=os.path.basename(files[0]),
    )


@router.get("/profile")
async def get_profile(
    session_id: str = Query(...),
    dataset_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get data profiling report."""
    # Get dataset
    if dataset_id is None:
        dataset_id = session_manager.get_current_dataset_id(session_id)
    
    if not dataset_id:
        raise HTTPException(status_code=404, detail="No dataset found")
    
    # Get DataFrame
    df = session_manager.get_dataframe(session_id, dataset_id)
    if df is None:
        dataset = await db.get(Dataset, dataset_id)
        if dataset:
            df = await data_manager.load_file(dataset.file_path)
    
    profile = data_profiler.profile(df)
    
    return {
        "dataset_id": dataset_id,
        "profile": profile,
    }


@router.post("/undo")
async def undo_last(
    session_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Undo last operation."""
    last_op = await session_manager.get_last_operation(db, session_id)
    
    if not last_op or not last_op.input_dataset_id:
        return {"message": "Nothing to undo"}
    
    # Restore previous dataset
    session_manager.set_current_dataset(session_id, last_op.input_dataset_id)
    
    return {
        "message": "Undone last operation",
        "restored_dataset": last_op.input_dataset_id,
        "undone_operation": last_op.id,
    }


@router.get("/datasets")
async def list_datasets(
    session_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """List all datasets in session."""
    from sqlalchemy import select
    from app.models import Dataset as DatasetModel

    session = await session_manager.get_session(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Query datasets explicitly instead of relying on lazy-loaded relationship
    result = await db.execute(
        select(DatasetModel).where(DatasetModel.session_id == session_id)
    )
    datasets = result.scalars().all()

    return {
        "datasets": [
            {
                "id": ds.id,
                "name": ds.name,
                "rows": ds.rows,
                "columns": ds.columns,
                "format": ds.format,
                "is_synthetic": ds.is_synthetic,
                "created_at": ds.created_at.isoformat(),
            }
            for ds in datasets
        ],
        "current_dataset": session_manager.get_current_dataset_id(session_id),
    }


@router.get("/datasets/all")
async def list_all_datasets(db: AsyncSession = Depends(get_db)):
    """List ALL datasets across all sessions."""
    from sqlalchemy import select
    from app.models import Dataset as DatasetModel

    result = await db.execute(select(DatasetModel).order_by(DatasetModel.created_at.desc()))
    datasets = result.scalars().all()

    return {
        "datasets": [
            {
                "id": ds.id,
                "name": ds.name,
                "rows": ds.rows,
                "columns": ds.columns,
                "format": ds.format,
                "is_synthetic": ds.is_synthetic,
                "session_id": ds.session_id,
                "created_at": ds.created_at.isoformat(),
            }
            for ds in datasets
        ],
        "total": len(datasets),
    }


@router.get("/datasets/{dataset_id}/data")
async def get_dataset_data(
    dataset_id: str,
    session_id: str = Query(...),
    limit: int = Query(100, description="Max rows to return"),
    offset: int = Query(0, description="Row offset"),
    db: AsyncSession = Depends(get_db),
):
    """Get dataset rows for preview."""
    from sqlalchemy import select
    from app.models import Dataset as DatasetModel

    # Verify dataset exists
    result = await db.execute(
        select(DatasetModel).where(
            DatasetModel.id == dataset_id,
            DatasetModel.session_id == session_id
        )
    )
    dataset = result.scalar_one_or_none()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    # Get DataFrame
    df = session_manager.get_dataframe(session_id, dataset_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Dataset data not found in memory")

    # Slice the data
    sliced_df = df.iloc[offset:offset + limit]
    
    # Convert to records format
    records = []
    for _, row in sliced_df.iterrows():
        record = {}
        for col in df.columns:
            val = row[col]
            # Convert NaN/NaT to None
            if pd.isna(val):
                record[col] = None
            else:
                record[col] = val.item() if hasattr(val, 'item') else val
        records.append(record)

    # Calculate real dataset stats
    null_counts = {col: int(v) for col, v in df.isnull().sum().items()}
    total_nulls = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    try:
        size_bytes = int(df.memory_usage(deep=True).sum())
    except Exception:
        size_bytes = int(df.memory_usage().sum())

    # Column type info
    column_types = {}
    for col in df.columns:
        dtype = str(df[col].dtype)
        if 'int' in dtype or 'float' in dtype:
            column_types[col] = 'number'
        elif 'bool' in dtype:
            column_types[col] = 'boolean'
        elif 'datetime' in dtype:
            column_types[col] = 'datetime'
        else:
            column_types[col] = 'string'

    return {
        "dataset_id": dataset_id,
        "columns": list(df.columns),
        "total_rows": len(df),
        "rows_returned": len(records),
        "offset": offset,
        "limit": limit,
        "data": records,
        "stats": {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "size_bytes": size_bytes,
            "total_nulls": total_nulls,
            "null_counts": null_counts,
            "duplicate_rows": duplicate_rows,
            "column_types": column_types,
        },
    }


@router.post("/compare")
async def compare_datasets(
    real_dataset_id: str = Body(...),
    synthetic_dataset_id: str = Body(...),
    session_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Compare real vs synthetic dataset."""
    # Get DataFrames
    real_df = session_manager.get_dataframe(session_id, real_dataset_id)
    synthetic_df = session_manager.get_dataframe(session_id, synthetic_dataset_id)
    
    if real_df is None or synthetic_df is None:
        raise HTTPException(status_code=404, detail="Dataset not found in memory")
    
    # Compare
    report = data_validator.get_validation_report(real_df, synthetic_df)
    
    return {
        "comparison": report,
        "quality_score": report.get("overall_quality_score", 0),
        "quality_grade": report.get("quality_grade", "N/A"),
    }


@router.post("/export")
async def export_data(
    format: str = Body("csv", embed=True),
    destination: str = Body("local", embed=True),
    session_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Export data to various formats/destinations."""
    current_dataset_id = session_manager.get_current_dataset_id(session_id)
    if not current_dataset_id:
        raise HTTPException(status_code=404, detail="No dataset selected")
    
    df = session_manager.get_dataframe(session_id, current_dataset_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    if destination == "local":
        file_id, file_path = await data_manager.save_file(df, format=format, session_id=session_id)
        return {
            "file_id": file_id,
            "file_path": file_path,
            "format": format,
        }
    
    elif destination == "s3":
        if not settings.ENABLE_S3:
            raise HTTPException(status_code=400, detail="S3 export not enabled")
        
        bucket = settings.AWS_BUCKET_NAME
        key = f"syno_ai/{generate_file_id()}.{format}"
        s3_path = await data_manager.export_to_s3(df, bucket, key, format)
        
        return {
            "s3_path": s3_path,
            "bucket": bucket,
            "key": key,
        }
    
    elif destination == "gcs":
        if not settings.ENABLE_GCS:
            raise HTTPException(status_code=400, detail="GCS export not enabled")
        
        bucket = settings.GCS_BUCKET_NAME
        blob_name = f"syno_ai/{generate_file_id()}.{format}"
        gcs_path = await data_manager.export_to_gcs(df, bucket, blob_name, format)
        
        return {
            "gcs_path": gcs_path,
            "bucket": bucket,
            "blob_name": blob_name,
        }
    
    else:
        raise HTTPException(status_code=400, detail=f"Unknown destination: {destination}")


@router.get("/operations")
async def get_operation_history(
    session_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Get operation history for session."""
    operations = await session_manager.get_operation_history(db, session_id)

    return {
        "operations": [
            {
                "id": op.id,
                "type": op.type,
                "command": op.command,
                "status": op.status,
                "created_at": op.created_at.isoformat(),
                "parameters": op.parameters,
                "result_summary": op.result_summary,
            }
            for op in operations
        ],
        "total": len(operations),
    }


@router.get("/operations/all")
async def get_all_operations(db: AsyncSession = Depends(get_db)):
    """Get ALL operations across all sessions."""
    from sqlalchemy import select
    from app.models.db_models import Operation as OperationModel, Dataset as DatasetModel

    result = await db.execute(
        select(OperationModel).order_by(OperationModel.created_at.desc())
    )
    operations = result.scalars().all()

    # Get dataset names for each operation
    dataset_names = {}
    for op in operations:
        if op.input_dataset_id and op.input_dataset_id not in dataset_names:
            ds_result = await db.execute(
                select(DatasetModel).where(DatasetModel.id == op.input_dataset_id)
            )
            ds = ds_result.scalar_one_or_none()
            if ds:
                dataset_names[op.input_dataset_id] = ds.name
        
        if op.output_dataset_id and op.output_dataset_id not in dataset_names:
            ds_result = await db.execute(
                select(DatasetModel).where(DatasetModel.id == op.output_dataset_id)
            )
            ds = ds_result.scalar_one_or_none()
            if ds:
                dataset_names[op.output_dataset_id] = ds.name

    return {
        "operations": [
            {
                "id": op.id,
                "type": op.type,
                "command": op.command,
                "status": op.status,
                "created_at": op.created_at.isoformat(),
                "parameters": op.parameters,
                "result_summary": op.result_summary,
                "input_dataset_name": dataset_names.get(op.input_dataset_id),
                "output_dataset_name": dataset_names.get(op.output_dataset_id),
            }
            for op in operations
        ],
        "total": len(operations),
    }


@router.get("/chat/history")
async def get_chat_history(
    session_id: str = Query(...),
    limit: int = Query(100),
    offset: int = Query(0),
):
    """Get chat message history for session."""
    session_data = session_manager.get_session_data(session_id)
    
    if not session_data:
        return {"messages": [], "total": 0}
    
    messages = session_data.get("messages", [])
    
    # Paginate
    total = len(messages)
    paginated_messages = messages[offset:offset + limit]
    
    return {
        "messages": paginated_messages,
        "total": total,
        "has_more": offset + limit < total
    }


@router.post("/chat/history/clear")
async def clear_chat_history(
    session_id: str = Query(...),
):
    """Clear chat history for session."""
    session_data = session_manager.get_session_data(session_id)
    
    if session_data and "messages" in session_data:
        session_data["messages"] = []
    
    return {"message": "Chat history cleared"}

