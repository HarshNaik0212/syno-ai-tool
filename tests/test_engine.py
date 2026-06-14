"""
Comprehensive Tests for Engine Module - Session Manager
"""
import pytest
import pandas as pd
import numpy as np
from unittest.mock import AsyncMock, MagicMock, patch
from app.engine import SessionManager
from app.models import Session, Dataset, Operation


class TestSessionManagerCreate:
    """Test session creation."""

    @pytest.mark.asyncio
    async def test_create_session(self):
        """Test creating a new session."""
        manager = SessionManager()

        # Mock database session
        mock_db = AsyncMock()
        mock_db.add = MagicMock()
        mock_db.commit = AsyncMock()
        mock_db.refresh = AsyncMock()

        def mock_session_init(*args, **kwargs):
            session = MagicMock()
            session.id = kwargs.get('id') or "test-id"
            session.created_at = kwargs.get('created_at')
            session.updated_at = kwargs.get('updated_at')
            session.user_id = kwargs.get('user_id')
            session.is_active = kwargs.get('is_active', True)
            return session

        with patch('app.engine.session_manager.Session', mock_session_init):
            session = await manager.create_session(mock_db, user_id="user123")

            assert manager.sessions["test-id"] is not None
            assert manager.sessions["test-id"]["user_id"] == "user123"

    @pytest.mark.asyncio
    async def test_create_session_without_user_id(self):
        """Test creating session without user ID."""
        manager = SessionManager()

        mock_db = AsyncMock()
        mock_db.add = MagicMock()
        mock_db.commit = AsyncMock()
        mock_db.refresh = AsyncMock()

        def mock_session_init(*args, **kwargs):
            session = MagicMock()
            session.id = "test-id"
            session.created_at = kwargs.get('created_at')
            return session

        with patch('app.engine.session_manager.Session', mock_session_init):
            session = await manager.create_session(mock_db)

            assert "test-id" in manager.sessions


class TestSessionManagerGet:
    """Test session retrieval."""

    @pytest.mark.asyncio
    async def test_get_session(self):
        """Test getting session from database."""
        manager = SessionManager()
        
        mock_db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=MagicMock())
        mock_db.execute = AsyncMock(return_value=mock_result)
        
        session = await manager.get_session(mock_db, "test-id")
        
        assert session is not None
        mock_db.execute.assert_called_once()

    def test_get_session_data(self):
        """Test getting session data from cache."""
        manager = SessionManager()
        manager.sessions["test-id"] = {
            "id": "test-id",
            "user_id": "user123",
            "current_dataset_id": None
        }
        
        data = manager.get_session_data("test-id")
        
        assert data is not None
        assert data["user_id"] == "user123"

    def test_get_nonexistent_session_data(self):
        """Test getting data for nonexistent session."""
        manager = SessionManager()
        
        data = manager.get_session_data("nonexistent")
        
        assert data is None


class TestSessionManagerClose:
    """Test session closing."""

    @pytest.mark.asyncio
    async def test_close_session(self):
        """Test closing a session."""
        manager = SessionManager()
        manager.sessions["test-id"] = {"id": "test-id"}
        manager.dataframes["test-id:ds1"] = pd.DataFrame()
        
        mock_db = AsyncMock()
        mock_session = MagicMock()
        mock_session.is_active = True
        
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=mock_session)
        mock_db.execute = AsyncMock(return_value=mock_result)
        mock_db.commit = AsyncMock()
        
        result = await manager.close_session(mock_db, "test-id")
        
        assert result is True
        assert "test-id" not in manager.sessions
        assert "test-id:ds1" not in manager.dataframes

    @pytest.mark.asyncio
    async def test_close_nonexistent_session(self):
        """Test closing nonexistent session."""
        manager = SessionManager()
        
        mock_db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=None)
        mock_db.execute = AsyncMock(return_value=mock_result)
        
        result = await manager.close_session(mock_db, "nonexistent")
        
        assert result is False


class TestSessionManagerDataset:
    """Test dataset management."""

    def test_set_current_dataset(self):
        """Test setting current dataset."""
        manager = SessionManager()
        manager.sessions["test-id"] = {"current_dataset_id": None}
        
        manager.set_current_dataset("test-id", "dataset123")
        
        assert manager.sessions["test-id"]["current_dataset_id"] == "dataset123"

    def test_get_current_dataset_id(self):
        """Test getting current dataset ID."""
        manager = SessionManager()
        manager.sessions["test-id"] = {"current_dataset_id": "dataset123"}
        
        dataset_id = manager.get_current_dataset_id("test-id")
        
        assert dataset_id == "dataset123"

    def test_get_current_dataset_id_none(self):
        """Test getting current dataset ID when not set."""
        manager = SessionManager()
        manager.sessions["test-id"] = {"current_dataset_id": None}
        
        dataset_id = manager.get_current_dataset_id("test-id")
        
        assert dataset_id is None

    def test_get_current_dataset_id_no_session(self):
        """Test getting current dataset ID for nonexistent session."""
        manager = SessionManager()
        
        dataset_id = manager.get_current_dataset_id("nonexistent")
        
        assert dataset_id is None


class TestSessionManagerDataFrames:
    """Test DataFrame caching."""

    def test_store_dataframe(self):
        """Test storing DataFrame."""
        manager = SessionManager()
        manager.sessions["test-id"] = {}
        
        df = pd.DataFrame({'a': [1, 2, 3]})
        manager.store_dataframe("test-id", "ds1", df)
        
        assert "test-id:ds1" in manager.dataframes

    def test_get_dataframe(self):
        """Test retrieving DataFrame."""
        manager = SessionManager()
        df = pd.DataFrame({'a': [1, 2, 3]})
        manager.dataframes["test-id:ds1"] = df
        
        result = manager.get_dataframe("test-id", "ds1")
        
        assert result is not None
        pd.testing.assert_frame_equal(result, df)

    def test_get_nonexistent_dataframe(self):
        """Test retrieving nonexistent DataFrame."""
        manager = SessionManager()
        
        result = manager.get_dataframe("test-id", "nonexistent")
        
        assert result is None

    def test_clean_session_dataframes(self):
        """Test cleaning session DataFrames."""
        manager = SessionManager()
        manager.dataframes = {
            "test-id:ds1": pd.DataFrame(),
            "test-id:ds2": pd.DataFrame(),
            "other-id:ds1": pd.DataFrame()
        }
        
        manager._clean_session_dataframes("test-id")
        
        assert "test-id:ds1" not in manager.dataframes
        assert "test-id:ds2" not in manager.dataframes
        assert "other-id:ds1" in manager.dataframes


class TestSessionManagerOperations:
    """Test operation management."""

    @pytest.mark.asyncio
    async def test_add_operation(self):
        """Test adding an operation."""
        manager = SessionManager()
        manager.sessions["test-id"] = {"operation_history": []}

        mock_db = AsyncMock()
        mock_db.add = MagicMock()
        mock_db.commit = AsyncMock()
        mock_db.refresh = AsyncMock()

        def mock_operation_init(*args, **kwargs):
            op = MagicMock()
            op.id = "op-id"
            return op

        with patch('app.engine.session_manager.Operation', mock_operation_init):
            operation = await manager.add_operation(
                mock_db,
                "test-id",
                "clean_data",
                "clean dataset",
                "input-ds",
                "output-ds",
                parameters={"strategy": "drop"},
                result_summary={"rows_removed": 10}
            )

            assert "op-id" in manager.sessions["test-id"]["operation_history"]

    @pytest.mark.asyncio
    async def test_get_operation_history(self):
        """Test getting operation history."""
        manager = SessionManager()
        
        mock_db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalars = MagicMock()
        mock_result.scalars().all = MagicMock(return_value=[])
        mock_db.execute = AsyncMock(return_value=mock_result)
        
        history = await manager.get_operation_history(mock_db, "test-id")
        
        assert isinstance(history, list)

    @pytest.mark.asyncio
    async def test_get_last_operation(self):
        """Test getting last operation."""
        manager = SessionManager()
        
        mock_db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalar_one_or_none = MagicMock(return_value=MagicMock())
        mock_db.execute = AsyncMock(return_value=mock_result)
        
        operation = await manager.get_last_operation(mock_db, "test-id")
        
        assert operation is not None


class TestSessionManagerMessages:
    """Test response message management."""

    def test_add_response_message(self):
        """Test adding response message."""
        manager = SessionManager()
        manager.sessions["test-id"] = {}
        
        manager.add_response_message("test-id", {
            "role": "assistant",
            "content": "Test message"
        })
        
        assert "messages" in manager.sessions["test-id"]
        assert len(manager.sessions["test-id"]["messages"]) == 1
        assert manager.sessions["test-id"]["messages"][0]["content"] == "Test message"

    def test_add_multiple_messages(self):
        """Test adding multiple messages."""
        manager = SessionManager()
        manager.sessions["test-id"] = {}
        
        manager.add_response_message("test-id", {"role": "user", "content": "Hi"})
        manager.add_response_message("test-id", {"role": "assistant", "content": "Hello"})
        
        assert len(manager.sessions["test-id"]["messages"]) == 2
