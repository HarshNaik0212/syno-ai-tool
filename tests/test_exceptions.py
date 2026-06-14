"""
Comprehensive Tests for Custom Exceptions
"""
import pytest
from app.utils.exceptions import (
    SynoAIException,
    DataUploadException,
    DataCleaningException,
    DataFormatException,
    SyntheticDataException,
    SessionException,
    IntentParseException,
    ExportException
)


class TestSynoAIException:
    """Test base SynoAIException."""

    def test_basic_exception(self):
        """Test basic exception creation."""
        exc = SynoAIException("Test error")
        
        assert str(exc) == "Test error"
        assert exc.code == "SYNO_AI_ERROR"

    def test_custom_code(self):
        """Test exception with custom code."""
        exc = SynoAIException("Test error", "CUSTOM_CODE")
        
        assert exc.code == "CUSTOM_CODE"

    def test_exception_raised(self):
        """Test that exception can be raised and caught."""
        with pytest.raises(SynoAIException) as exc_info:
            raise SynoAIException("Test error")
        
        assert "Test error" in str(exc_info.value)


class TestDataUploadException:
    """Test DataUploadException."""

    def test_exception_message(self):
        """Test exception message."""
        exc = DataUploadException("Upload failed")
        
        assert str(exc) == "Upload failed"
        assert exc.code == "DATA_UPLOAD_ERROR"

    def test_exception_raised(self):
        """Test that exception can be raised."""
        with pytest.raises(DataUploadException):
            raise DataUploadException("File too large")


class TestDataCleaningException:
    """Test DataCleaningException."""

    def test_exception_message(self):
        """Test exception message."""
        exc = DataCleaningException("Cleaning failed")
        
        assert str(exc) == "Cleaning failed"
        assert exc.code == "DATA_CLEANING_ERROR"


class TestDataFormatException:
    """Test DataFormatException."""

    def test_exception_message(self):
        """Test exception message."""
        exc = DataFormatException("Format error")
        
        assert str(exc) == "Format error"
        assert exc.code == "DATA_FORMAT_ERROR"

    def test_exception_raised(self):
        """Test that exception can be raised."""
        with pytest.raises(DataFormatException):
            raise DataFormatException("Invalid format")


class TestSyntheticDataException:
    """Test SyntheticDataException."""

    def test_exception_message(self):
        """Test exception message."""
        exc = SyntheticDataException("Generation failed")
        
        assert str(exc) == "Generation failed"
        assert exc.code == "SYNTHETIC_DATA_ERROR"


class TestSessionException:
    """Test SessionException."""

    def test_exception_message(self):
        """Test exception message."""
        exc = SessionException("Session error")
        
        assert str(exc) == "Session error"
        assert exc.code == "SESSION_ERROR"


class TestIntentParseException:
    """Test IntentParseException."""

    def test_exception_message(self):
        """Test exception message."""
        exc = IntentParseException("Parse failed")
        
        assert str(exc) == "Parse failed"
        assert exc.code == "INTENT_PARSE_ERROR"


class TestExportException:
    """Test ExportException."""

    def test_exception_message(self):
        """Test exception message."""
        exc = ExportException("Export failed")
        
        assert str(exc) == "Export failed"
        assert exc.code == "EXPORT_ERROR"


class TestExceptionInheritance:
    """Test exception inheritance hierarchy."""

    def test_all_exceptions_inherit_from_synoai(self):
        """Test that all exceptions inherit from SynoAIException."""
        exceptions = [
            DataUploadException,
            DataCleaningException,
            DataFormatException,
            SyntheticDataException,
            SessionException,
            IntentParseException,
            ExportException
        ]
        
        for exc_class in exceptions:
            exc = exc_class("Test")
            assert isinstance(exc, SynoAIException)

    def test_catch_base_exception(self):
        """Test catching base exception."""
        with pytest.raises(SynoAIException):
            raise DataUploadException("Upload failed")
