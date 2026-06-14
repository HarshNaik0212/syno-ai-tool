"""
Comprehensive Tests for Database Models
"""
import pytest
from datetime import datetime
from app.models.db_models import Base, Session, Dataset, Operation, ModelRegistry
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def db_session():
    """Create in-memory database session for testing."""
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


class TestSessionModel:
    """Test Session model."""

    def test_create_session(self, db_session):
        """Test creating a session."""
        session = Session(
            id="test-session-id",
            user_id="user123",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            is_active=True
        )
        
        db_session.add(session)
        db_session.commit()
        
        assert session.id == "test-session-id"
        assert session.user_id == "user123"
        assert session.is_active is True

    def test_session_default_values(self, db_session):
        """Test session default values."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        retrieved = db_session.query(Session).filter_by(id="test-id").first()
        assert retrieved.is_active is True
        assert retrieved.user_id is None

    def test_session_relationship_datasets(self, db_session):
        """Test session-dataset relationship."""
        session = Session(id="test-id", user_id="user123")
        db_session.add(session)
        db_session.commit()
        
        dataset = Dataset(
            id="ds1",
            session_id="test-id",
            name="test.csv",
            file_path="/tmp/test.csv",
            format="csv",
            rows=100,
            columns=5
        )
        db_session.add(dataset)
        db_session.commit()
        
        retrieved_session = db_session.query(Session).filter_by(id="test-id").first()
        assert len(retrieved_session.datasets) == 1
        assert retrieved_session.datasets[0].id == "ds1"

    def test_session_relationship_operations(self, db_session):
        """Test session-operation relationship."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        operation = Operation(
            id="op1",
            session_id="test-id",
            type="clean_data",
            command="clean dataset",
            input_dataset_id="ds1",
            status="completed"
        )
        db_session.add(operation)
        db_session.commit()
        
        retrieved_session = db_session.query(Session).filter_by(id="test-id").first()
        assert len(retrieved_session.operations) == 1


class TestDatasetModel:
    """Test Dataset model."""

    def test_create_dataset(self, db_session):
        """Test creating a dataset."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        dataset = Dataset(
            id="ds1",
            session_id="test-id",
            name="test.csv",
            file_path="/tmp/test.csv",
            format="csv",
            rows=100,
            columns=5,
            size_mb=1.5
        )
        
        db_session.add(dataset)
        db_session.commit()
        
        assert dataset.id == "ds1"
        assert dataset.rows == 100
        assert dataset.columns == 5

    def test_dataset_default_values(self, db_session):
        """Test dataset default values."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        dataset = Dataset(
            id="ds1",
            session_id="test-id",
            name="test.csv",
            file_path="/tmp/test.csv"
        )
        db_session.add(dataset)
        db_session.commit()
        
        retrieved = db_session.query(Dataset).filter_by(id="ds1").first()
        assert retrieved.is_synthetic is False
        assert retrieved.format == "csv"
        assert retrieved.rows == 0
        assert retrieved.columns == 0

    def test_dataset_synthetic_flag(self, db_session):
        """Test synthetic dataset flag."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        dataset = Dataset(
            id="ds1",
            session_id="test-id",
            name="synthetic.csv",
            file_path="/tmp/synthetic.csv",
            is_synthetic=True
        )
        db_session.add(dataset)
        db_session.commit()
        
        retrieved = db_session.query(Dataset).filter_by(id="ds1").first()
        assert retrieved.is_synthetic is True

    def test_dataset_parent_relationship(self, db_session):
        """Test dataset parent-child relationship."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        parent = Dataset(
            id="parent",
            session_id="test-id",
            name="original.csv",
            file_path="/tmp/original.csv"
        )
        db_session.add(parent)
        db_session.commit()
        
        child = Dataset(
            id="child",
            session_id="test-id",
            name="cleaned.csv",
            file_path="/tmp/cleaned.csv",
            parent_dataset_id="parent"
        )
        db_session.add(child)
        db_session.commit()
        
        retrieved_child = db_session.query(Dataset).filter_by(id="child").first()
        assert retrieved_child.parent_dataset_id == "parent"

    def test_dataset_metadata_json(self, db_session):
        """Test dataset metadata JSON storage."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        dataset = Dataset(
            id="ds1",
            session_id="test-id",
            name="test.csv",
            file_path="/tmp/test.csv",
            metadata_json={"columns": ["a", "b", "c"], "encoding": "utf-8"}
        )
        db_session.add(dataset)
        db_session.commit()
        
        retrieved = db_session.query(Dataset).filter_by(id="ds1").first()
        assert retrieved.metadata_json["columns"] == ["a", "b", "c"]


class TestOperationModel:
    """Test Operation model."""

    def test_create_operation(self, db_session):
        """Test creating an operation."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        operation = Operation(
            id="op1",
            session_id="test-id",
            type="clean_data",
            command="clean dataset",
            input_dataset_id="ds1",
            status="completed"
        )
        
        db_session.add(operation)
        db_session.commit()
        
        assert operation.id == "op1"
        assert operation.type == "clean_data"
        assert operation.status == "completed"

    def test_operation_default_values(self, db_session):
        """Test operation default values."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        operation = Operation(
            id="op1",
            session_id="test-id",
            type="clean_data",
            command="clean",
            input_dataset_id="ds1"
        )
        db_session.add(operation)
        db_session.commit()
        
        retrieved = db_session.query(Operation).filter_by(id="op1").first()
        assert retrieved.status == "pending"
        assert retrieved.parameters == {}
        assert retrieved.result_summary == {}

    def test_operation_with_parameters(self, db_session):
        """Test operation with parameters."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        operation = Operation(
            id="op1",
            session_id="test-id",
            type="clean_data",
            command="clean",
            input_dataset_id="ds1",
            parameters={"strategy": "drop", "columns": ["a", "b"]},
            result_summary={"rows_removed": 10}
        )
        db_session.add(operation)
        db_session.commit()
        
        retrieved = db_session.query(Operation).filter_by(id="op1").first()
        assert retrieved.parameters["strategy"] == "drop"
        assert retrieved.result_summary["rows_removed"] == 10

    def test_operation_with_error(self, db_session):
        """Test operation with error message."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        operation = Operation(
            id="op1",
            session_id="test-id",
            type="generate_synthetic",
            command="generate",
            input_dataset_id="ds1",
            status="failed",
            error_message="Model training failed"
        )
        db_session.add(operation)
        db_session.commit()
        
        retrieved = db_session.query(Operation).filter_by(id="op1").first()
        assert retrieved.status == "failed"
        assert retrieved.error_message == "Model training failed"


class TestModelRegistryModel:
    """Test ModelRegistry model."""

    def test_create_model_registry(self, db_session):
        """Test creating a model registry entry."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        model = ModelRegistry(
            id="model1",
            name="CTGAN Model",
            model_type="CTGAN",
            session_id="test-id",
            dataset_id="ds1",
            model_path="/tmp/model.pkl"
        )
        
        db_session.add(model)
        db_session.commit()
        
        assert model.id == "model1"
        assert model.model_type == "CTGAN"

    def test_model_default_values(self, db_session):
        """Test model registry default values."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        model = ModelRegistry(
            id="model1",
            name="TVAE Model",
            model_type="TVAE",
            session_id="test-id",
            dataset_id="ds1",
            model_path="/tmp/model.pkl"
        )
        db_session.add(model)
        db_session.commit()
        
        retrieved = db_session.query(ModelRegistry).filter_by(id="model1").first()
        assert retrieved.is_active is True
        assert retrieved.config == {}
        assert retrieved.metrics == {}

    def test_model_config_and_metrics(self, db_session):
        """Test model config and metrics storage."""
        session = Session(id="test-id")
        db_session.add(session)
        db_session.commit()
        
        model = ModelRegistry(
            id="model1",
            name="CTGAN",
            model_type="CTGAN",
            session_id="test-id",
            dataset_id="ds1",
            model_path="/tmp/model.pkl",
            config={"epochs": 100, "verbose": True},
            metrics={"loss": 0.05, "accuracy": 0.95}
        )
        db_session.add(model)
        db_session.commit()
        
        retrieved = db_session.query(ModelRegistry).filter_by(id="model1").first()
        assert retrieved.config["epochs"] == 100
        assert retrieved.metrics["loss"] == 0.05
