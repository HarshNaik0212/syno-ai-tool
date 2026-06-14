"""
Session Manager - Handles user sessions and dataset state
"""
from typing import Dict, List, Optional, Any
from datetime import datetime
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Session, Dataset, Operation
from app.utils import logger, generate_session_id, generate_file_id
from app.utils.exceptions import SessionException


class SessionManager:
    """Manage user sessions and dataset state."""
    
    def __init__(self):
        self.sessions: Dict[str, dict] = {}  # In-memory session cache
        self.dataframes: Dict[str, pd.DataFrame] = {}  # In-memory DataFrames
    
    async def create_session(self, db: AsyncSession, user_id: str = None) -> Session:
        """Create a new session."""
        session_id = generate_session_id()
        
        db_session = Session(
            id=session_id,
            user_id=user_id,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            is_active=True,
        )
        
        db.add(db_session)
        await db.commit()
        await db.refresh(db_session)
        
        # Initialize in-memory cache
        self.sessions[session_id] = {
            "id": session_id,
            "user_id": user_id,
            "created_at": db_session.created_at,
            "current_dataset_id": None,
            "operation_history": [],
        }
        
        logger.info(f"Created new session: {session_id}")
        return db_session
    
    async def get_session(self, db: AsyncSession, session_id: str) -> Optional[Session]:
        """Get session by ID and populate in-memory cache if needed."""
        result = await db.execute(
            select(Session).where(Session.id == session_id)
        )
        session = result.scalar_one_or_none()
        
        # Populate in-memory cache if not exists
        if session and session_id not in self.sessions:
            # Try to find the most recent dataset for this session
            ds_result = await db.execute(
                select(Dataset)
                .where(Dataset.session_id == session_id)
                .order_by(Dataset.created_at.desc())
                .limit(1)
            )
            latest_dataset = ds_result.scalar_one_or_none()
            
            self.sessions[session_id] = {
                "id": session_id,
                "user_id": session.user_id,
                "created_at": session.created_at,
                "current_dataset_id": latest_dataset.id if latest_dataset else None,
                "operation_history": [],
            }
            if latest_dataset:
                logger.debug(f"Restored current_dataset_id from DB: {latest_dataset.id}")
            logger.debug(f"Populated in-memory cache for session {session_id}")
        
        return session
    
    async def close_session(self, db: AsyncSession, session_id: str) -> bool:
        """Close/end a session."""
        session = await self.get_session(db, session_id)
        if session:
            session.is_active = False
            session.updated_at = datetime.utcnow()
            await db.commit()
            
            # Clean up in-memory data
            self.sessions.pop(session_id, None)
            self._clean_session_dataframes(session_id)
            
            logger.info(f"Closed session: {session_id}")
            return True
        return False
    
    def get_session_data(self, session_id: str) -> Optional[dict]:
        """Get session data from cache."""
        return self.sessions.get(session_id)
    
    def set_current_dataset(self, session_id: str, dataset_id: str):
        """Set the current active dataset for a session."""
        if session_id in self.sessions:
            self.sessions[session_id]["current_dataset_id"] = dataset_id
            logger.info(f"Set current dataset for session {session_id}: {dataset_id}")
    
    def get_current_dataset_id(self, session_id: str) -> Optional[str]:
        """Get current dataset ID for a session."""
        session_data = self.sessions.get(session_id)
        if session_data:
            return session_data.get("current_dataset_id")
        return None
    
    def store_dataframe(self, session_id: str, dataset_id: str, df: pd.DataFrame):
        """Store DataFrame in memory cache."""
        key = f"{session_id}:{dataset_id}"
        self.dataframes[key] = df.copy()
        logger.debug(f"Stored DataFrame: {key} with shape {df.shape}")
    
    def get_dataframe(self, session_id: str, dataset_id: str) -> Optional[pd.DataFrame]:
        """Get DataFrame from cache."""
        key = f"{session_id}:{dataset_id}"
        return self.dataframes.get(key)
    
    def _clean_session_dataframes(self, session_id: str):
        """Clean all DataFrames for a session."""
        keys_to_remove = [k for k in self.dataframes.keys() if k.startswith(f"{session_id}:")]
        for key in keys_to_remove:
            self.dataframes.pop(key, None)
        logger.info(f"Cleaned {len(keys_to_remove)} DataFrames for session {session_id}")
    
    async def add_operation(
        self,
        db: AsyncSession,
        session_id: str,
        operation_type: str,
        command: str,
        input_dataset_id: str,
        output_dataset_id: str = None,
        parameters: dict = None,
        result_summary: dict = None,
        status: str = "completed",
        error_message: str = None,
    ) -> Operation:
        """Add an operation to the history."""
        op_id = generate_file_id()
        
        operation = Operation(
            id=op_id,
            session_id=session_id,
            type=operation_type,
            command=command,
            status=status,
            input_dataset_id=input_dataset_id,
            output_dataset_id=output_dataset_id,
            parameters=parameters or {},
            result_summary=result_summary or {},
            error_message=error_message,
            created_at=datetime.utcnow(),
            completed_at=datetime.utcnow() if status != "pending" else None,
        )
        
        db.add(operation)
        await db.commit()
        await db.refresh(operation)
        
        # Update session cache
        if session_id in self.sessions:
            self.sessions[session_id]["operation_history"].append(op_id)
        
        logger.info(f"Added operation: {op_id} ({operation_type})")
        return operation
    
    async def get_operation_history(self, db: AsyncSession, session_id: str) -> List[Operation]:
        """Get operation history for a session."""
        result = await db.execute(
            select(Operation)
            .where(Operation.session_id == session_id)
            .order_by(Operation.created_at.desc())
        )
        return list(result.scalars().all())
    
    async def get_last_operation(self, db: AsyncSession, session_id: str) -> Optional[Operation]:
        """Get the last operation for a session."""
        result = await db.execute(
            select(Operation)
            .where(Operation.session_id == session_id)
            .order_by(Operation.created_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
    
    def add_response_message(self, session_id: str, message: dict):
        """Add a response message to session history (for chat context)."""
        if session_id in self.sessions:
            if "messages" not in self.sessions[session_id]:
                self.sessions[session_id]["messages"] = []
            self.sessions[session_id]["messages"].append({
                "timestamp": datetime.utcnow().isoformat(),
                **message
            })


# Global session manager instance
session_manager = SessionManager()
