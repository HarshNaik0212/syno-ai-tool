"""
Comprehensive Tests for API Routes
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
import pandas as pd
import os


class TestRootEndpoints:
    """Test root and health endpoints."""

    def test_root(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "Syno AI"
        assert data["version"] == "0.1.0"
        assert data["docs"] == "/docs"
        assert data["health"] == "/health"

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "syno-ai"


class TestSessionEndpoints:
    """Test session management endpoints."""

    def test_create_session(self, client):
        """Test session creation."""
        response = client.post("/api/v1/session/create")
        assert response.status_code == 200
        data = response.json()
        assert "session_id" in data
        assert "created_at" in data
        assert "message" in data

    def test_get_session_info(self, client):
        """Test getting session info."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        response = client.get(f"/api/v1/session/{session_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["session_id"] == session_id
        assert "is_active" in data
        assert "datasets" in data

    def test_get_nonexistent_session(self, client):
        """Test getting info for nonexistent session."""
        response = client.get("/api/v1/session/nonexistent")
        assert response.status_code == 404

    def test_list_datasets_empty(self, client):
        """Test listing datasets for empty session."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        response = client.get(
            "/api/v1/datasets",
            params={"session_id": session_id},
        )
        assert response.status_code == 200
        data = response.json()
        assert "datasets" in data
        assert len(data["datasets"]) == 0


class TestUploadEndpoints:
    """Test file upload endpoints."""

    def test_upload_csv_file(self, client, sample_csv_path):
        """Test uploading a CSV file."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        with open(sample_csv_path, "rb") as f:
            response = client.post(
                "/api/v1/upload",
                files={"files": ("iris.csv", f, "text/csv")},
                params={"session_id": session_id},
            )

        assert response.status_code == 200
        data = response.json()
        assert "files" in data
        assert len(data["files"]) == 1
        assert data["files"][0]["format"] == "csv"
        assert "rows" in data["files"][0]
        assert "columns" in data["files"][0]

    def test_upload_parquet_file(self, client, sample_parquet_path):
        """Test uploading a Parquet file."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        with open(sample_parquet_path, "rb") as f:
            response = client.post(
                "/api/v1/upload",
                files={"files": ("iris.parquet", f, "application/parquet")},
                params={"session_id": session_id},
            )

        assert response.status_code == 200
        data = response.json()
        assert data["files"][0]["format"] == "parquet"

    def test_upload_excel_file(self, client, sample_excel_path):
        """Test uploading an Excel file."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        with open(sample_excel_path, "rb") as f:
            response = client.post(
                "/api/v1/upload",
                files={"files": ("iris.xlsx", f, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
                params={"session_id": session_id},
            )

        assert response.status_code == 200
        data = response.json()
        assert data["files"][0]["format"] == "xlsx"

    def test_upload_multiple_files(self, client, sample_csv_path, sample_parquet_path):
        """Test uploading multiple files."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        files = []
        with open(sample_csv_path, "rb") as f1:
            with open(sample_parquet_path, "rb") as f2:
                files = [
                    ("files", ("iris.csv", f1, "text/csv")),
                    ("files", ("iris.parquet", f2, "application/parquet")),
                ]
                response = client.post(
                    "/api/v1/upload",
                    files=files,
                    params={"session_id": session_id},
                )

        assert response.status_code == 200
        data = response.json()
        assert len(data["files"]) == 2

    def test_upload_to_invalid_session(self, client, sample_csv_path):
        """Test uploading to nonexistent session."""
        with open(sample_csv_path, "rb") as f:
            response = client.post(
                "/api/v1/upload",
                files={"files": ("iris.csv", f, "text/csv")},
                params={"session_id": "nonexistent"},
            )

        assert response.status_code == 404


class TestChatEndpoints:
    """Test chat endpoints."""

    def test_chat_without_dataset(self, client):
        """Test chat when no dataset is loaded."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        response = client.post(
            "/api/v1/chat",
            json={"message": "show stats"},
            params={"session_id": session_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    def test_chat_profile_command(self, client, sample_csv_path):
        """Test chat with profile command."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        with open(sample_csv_path, "rb") as f:
            client.post(
                "/api/v1/upload",
                files={"files": ("iris.csv", f, "text/csv")},
                params={"session_id": session_id},
            )

        response = client.post(
            "/api/v1/chat",
            json={"message": "show me summary statistics"},
            params={"session_id": session_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "intent" in data

    def test_chat_export_command(self, client, sample_csv_path):
        """Test chat with export command."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        with open(sample_csv_path, "rb") as f:
            client.post(
                "/api/v1/upload",
                files={"files": ("iris.csv", f, "text/csv")},
                params={"session_id": session_id},
            )

        response = client.post(
            "/api/v1/chat",
            json={"message": "save as csv"},
            params={"session_id": session_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data


class TestProfileEndpoints:
    """Test profiling endpoints."""

    def test_get_profile(self, client, sample_csv_path):
        """Test getting data profile."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        with open(sample_csv_path, "rb") as f:
            upload_response = client.post(
                "/api/v1/upload",
                files={"files": ("iris.csv", f, "text/csv")},
                params={"session_id": session_id},
            )
            dataset_id = upload_response.json()["current_dataset"]

        response = client.get(
            "/api/v1/profile",
            params={"session_id": session_id, "dataset_id": dataset_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert "profile" in data
        assert "overview" in data["profile"]

    def test_get_profile_no_dataset(self, client):
        """Test profile with no dataset."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        response = client.get(
            "/api/v1/profile",
            params={"session_id": session_id},
        )

        assert response.status_code == 404


class TestUndoEndpoints:
    """Test undo endpoints."""

    def test_undo_nothing(self, client):
        """Test undo when there's nothing to undo."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        response = client.post(
            "/api/v1/undo",
            params={"session_id": session_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert "message" in data

    def test_undo_endpoint(self, client):
        """Test undo endpoint."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        response = client.post(
            "/api/v1/undo",
            params={"session_id": session_id},
        )

        assert response.status_code == 200


class TestOperationsEndpoints:
    """Test operations history endpoint."""

    def test_get_operations_empty(self, client):
        """Test getting operations history when empty."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        response = client.get(
            "/api/v1/operations",
            params={"session_id": session_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert "operations" in data
        assert len(data["operations"]) == 0
        assert data["total"] == 0


class TestCompareEndpoints:
    """Test comparison endpoints."""

    def test_compare_datasets(self, client, sample_csv_path):
        """Test dataset comparison."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        # Upload first dataset
        with open(sample_csv_path, "rb") as f:
            upload1 = client.post(
                "/api/v1/upload",
                files={"files": ("iris1.csv", f, "text/csv")},
                params={"session_id": session_id},
            )
            dataset1_id = upload1.json()["current_dataset"]

        # Upload second dataset
        with open(sample_csv_path, "rb") as f:
            upload2 = client.post(
                "/api/v1/upload",
                files={"files": ("iris2.csv", f, "text/csv")},
                params={"session_id": session_id},
            )
            dataset2_id = upload2.json()["current_dataset"]

        response = client.post(
            "/api/v1/compare",
            json={
                "real_dataset_id": dataset1_id,
                "synthetic_dataset_id": dataset2_id,
            },
            params={"session_id": session_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert "comparison" in data


class TestExportEndpoints:
    """Test export endpoints."""

    def test_export_local_csv(self, client, sample_csv_path):
        """Test exporting to local CSV."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        with open(sample_csv_path, "rb") as f:
            client.post(
                "/api/v1/upload",
                files={"files": ("iris.csv", f, "text/csv")},
                params={"session_id": session_id},
            )

        response = client.post(
            "/api/v1/export",
            json={"format": "csv", "destination": "local"},
            params={"session_id": session_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert "file_id" in data
        assert "file_path" in data
        assert data["format"] == "csv"

    def test_export_local_parquet(self, client, sample_csv_path):
        """Test exporting to local Parquet."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        with open(sample_csv_path, "rb") as f:
            client.post(
                "/api/v1/upload",
                files={"files": ("iris.csv", f, "text/csv")},
                params={"session_id": session_id},
            )

        response = client.post(
            "/api/v1/export",
            json={"format": "parquet", "destination": "local"},
            params={"session_id": session_id},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "parquet"

    def test_export_no_dataset(self, client):
        """Test export with no dataset."""
        session_response = client.post("/api/v1/session/create")
        session_id = session_response.json()["session_id"]

        response = client.post(
            "/api/v1/export",
            json={"format": "csv", "destination": "local"},
            params={"session_id": session_id},
        )

        assert response.status_code == 404
