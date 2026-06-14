"""
Comprehensive Tests for Utility Functions
"""
import pytest
import pandas as pd
import uuid
from pathlib import Path
from app.utils.helpers import (
    generate_file_id,
    generate_session_id,
    get_file_hash,
    detect_file_format,
    get_file_size_mb,
    is_large_file,
    safe_read_csv,
    format_number
)


class TestGenerateFileId:
    """Test file ID generation."""

    def test_generate_file_id(self):
        """Test generating unique file ID."""
        file_id = generate_file_id()
        
        assert isinstance(file_id, str)
        assert len(file_id) > 0
        # Should be valid UUID
        uuid.UUID(file_id)

    def test_generate_file_id_unique(self):
        """Test that generated IDs are unique."""
        id1 = generate_file_id()
        id2 = generate_file_id()
        
        assert id1 != id2


class TestGenerateSessionId:
    """Test session ID generation."""

    def test_generate_session_id(self):
        """Test generating unique session ID."""
        session_id = generate_session_id()
        
        assert isinstance(session_id, str)
        assert len(session_id) > 0
        # Should be valid UUID
        uuid.UUID(session_id)

    def test_generate_session_id_unique(self):
        """Test that session IDs are unique."""
        id1 = generate_session_id()
        id2 = generate_session_id()
        
        assert id1 != id2


class TestGetFileHash:
    """Test file hash generation."""

    def test_get_file_hash(self, sample_csv_path):
        """Test generating file hash."""
        file_hash = get_file_hash(sample_csv_path)
        
        assert isinstance(file_hash, str)
        assert len(file_hash) == 32  # MD5 hash length

    def test_same_file_same_hash(self, sample_csv_path):
        """Test that same file produces same hash."""
        hash1 = get_file_hash(sample_csv_path)
        hash2 = get_file_hash(sample_csv_path)
        
        assert hash1 == hash2

    def test_different_files_different_hash(self, sample_csv_path, sample_parquet_path):
        """Test that different files produce different hashes."""
        hash1 = get_file_hash(sample_csv_path)
        hash2 = get_file_hash(sample_parquet_path)
        
        assert hash1 != hash2


class TestDetectFileFormat:
    """Test file format detection."""

    def test_detect_csv_format(self, sample_csv_path):
        """Test detecting CSV format."""
        fmt = detect_file_format(sample_csv_path)
        assert fmt == 'csv'

    def test_detect_parquet_format(self, sample_parquet_path):
        """Test detecting Parquet format."""
        fmt = detect_file_format(sample_parquet_path)
        assert fmt == 'parquet'

    def test_detect_excel_format(self, sample_excel_path):
        """Test detecting Excel format."""
        fmt = detect_file_format(sample_excel_path)
        assert fmt == 'excel'

    def test_detect_json_format(self, tmp_path):
        """Test detecting JSON format."""
        json_file = tmp_path / "test.json"
        json_file.write_text("{}")
        
        fmt = detect_file_format(str(json_file))
        assert fmt == 'json'

    def test_detect_unknown_format(self, tmp_path):
        """Test detecting unknown format."""
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("test")
        
        fmt = detect_file_format(str(txt_file))
        assert fmt == 'unknown'


class TestGetFileSizeMB:
    """Test file size calculation."""

    def test_get_file_size_mb(self, sample_csv_path):
        """Test getting file size in MB."""
        size_mb = get_file_size_mb(sample_csv_path)
        
        assert isinstance(size_mb, float)
        assert size_mb > 0

    def test_file_size_reasonable(self, sample_csv_path):
        """Test that file size is reasonable."""
        size_mb = get_file_size_mb(sample_csv_path)
        
        # CSV files should be small
        assert size_mb < 100


class TestIsLargeFile:
    """Test large file detection."""

    def test_small_file_not_large(self, sample_csv_path):
        """Test that small file is not considered large."""
        assert is_large_file(sample_csv_path, threshold_gb=5.0) is False

    def test_large_file_detection(self, tmp_path):
        """Test large file detection with small threshold."""
        # Create a file
        file_path = tmp_path / "test.csv"
        pd.DataFrame({'a': range(100)}).to_csv(file_path, index=False)
        
        # With very small threshold, should be large
        assert is_large_file(str(file_path), threshold_gb=0.0000001) is True


class TestSafeReadCSV:
    """Test safe CSV reading."""

    def test_safe_read_csv(self, sample_csv_path):
        """Test safe CSV reading."""
        df = safe_read_csv(sample_csv_path)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0

    def test_safe_read_csv_with_nrows(self, sample_csv_path):
        """Test safe CSV reading with row limit."""
        df = safe_read_csv(sample_csv_path, nrows=5)
        
        assert len(df) <= 5

    def test_safe_read_csv_encoding_fallback(self, tmp_path):
        """Test safe CSV reading with encoding fallback."""
        # Create CSV with non-UTF8 encoding
        csv_file = tmp_path / "test.csv"
        with open(csv_file, 'w', encoding='latin-1') as f:
            f.write("name,age\nJosé,25\n")
        
        df = safe_read_csv(str(csv_file))
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 1


class TestFormatNumber:
    """Test number formatting."""

    def test_format_small_number(self):
        """Test formatting small number."""
        result = format_number(123.45)
        assert result == "123.45"

    def test_format_thousands(self):
        """Test formatting thousands."""
        result = format_number(1234.56)
        assert result == "1.23K"

    def test_format_millions(self):
        """Test formatting millions."""
        result = format_number(1234567.89)
        assert result == "1.23M"

    def test_format_billions(self):
        """Test formatting billions."""
        result = format_number(1234567890.12)
        assert result == "1.23B"

    def test_format_zero(self):
        """Test formatting zero."""
        result = format_number(0)
        assert result == "0.00"

    def test_format_negative(self):
        """Test formatting negative number."""
        result = format_number(-1234.56)
        assert "K" in result or "1234.56" in result
