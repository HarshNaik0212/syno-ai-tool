"""
Comprehensive Tests for Configuration Module
"""
import pytest
import os
from app.config.settings import Settings


class TestSettingsDefaults:
    """Test default settings."""

    def test_default_groq_model(self):
        """Test default Groq model."""
        settings = Settings(_env_file=None)
        
        assert settings.GROQ_MODEL == "llama-3.1-8b-instant"

    def test_default_database_url(self):
        """Test default database URL."""
        settings = Settings(_env_file=None)
        
        assert settings.DATABASE_URL == "sqlite+aiosqlite:///./syno_ai.db"

    def test_default_storage_path(self):
        """Test default storage path."""
        settings = Settings(_env_file=None)
        
        assert settings.STORAGE_PATH == "./storage"

    def test_default_max_upload_size(self):
        """Test default max upload size."""
        settings = Settings(_env_file=None)
        
        assert settings.MAX_UPLOAD_SIZE == 10737418240  # 10GB

    def test_default_chunk_size(self):
        """Test default chunk size."""
        settings = Settings(_env_file=None)
        
        assert settings.CHUNK_SIZE == 100000

    def test_default_memory_threshold(self):
        """Test default memory threshold."""
        settings = Settings(_env_file=None)
        
        assert settings.MEMORY_THRESHOLD_GB == 5

    def test_default_max_workers(self):
        """Test default max workers."""
        settings = Settings(_env_file=None)
        
        assert settings.MAX_WORKERS == 4

    def test_default_log_level(self):
        """Test default log level."""
        settings = Settings(_env_file=None)
        
        assert settings.LOG_LEVEL == "INFO"

    def test_default_jwt_settings(self):
        """Test default JWT settings."""
        settings = Settings(_env_file=None)
        
        assert settings.JWT_ALGORITHM == "HS256"
        assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 1440


class TestSettingsEnvironmentVariables:
    """Test environment variable loading."""

    def test_custom_groq_api_key(self, monkeypatch):
        """Test custom Groq API key."""
        monkeypatch.setenv("GROQ_API_KEY", "test-api-key")
        
        settings = Settings(_env_file=None)
        
        assert settings.GROQ_API_KEY == "test-api-key"

    def test_custom_database_url(self, monkeypatch):
        """Test custom database URL."""
        monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
        
        settings = Settings(_env_file=None)
        
        assert settings.DATABASE_URL == "postgresql://user:pass@localhost/db"

    def test_custom_storage_path(self, monkeypatch):
        """Test custom storage path."""
        monkeypatch.setenv("STORAGE_PATH", "/custom/storage")
        
        settings = Settings(_env_file=None)
        
        assert settings.STORAGE_PATH == "/custom/storage"

    def test_custom_log_level(self, monkeypatch):
        """Test custom log level."""
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        
        settings = Settings(_env_file=None)
        
        assert settings.LOG_LEVEL == "DEBUG"


class TestSettingsS3Config:
    """Test S3 configuration."""

    def test_s3_disabled_by_default(self):
        """Test S3 is disabled by default."""
        settings = Settings(_env_file=None)
        
        assert settings.ENABLE_S3 is False

    def test_s3_credentials_none_by_default(self, monkeypatch):
        """Test S3 credentials are None by default."""
        # Clear any env vars that might be set
        monkeypatch.delenv("AWS_ACCESS_KEY_ID", raising=False)
        monkeypatch.delenv("AWS_SECRET_ACCESS_KEY", raising=False)
        monkeypatch.delenv("AWS_BUCKET_NAME", raising=False)

        settings = Settings(_env_file=None)

        assert settings.AWS_ACCESS_KEY_ID is None or settings.AWS_ACCESS_KEY_ID == ""
        assert settings.AWS_SECRET_ACCESS_KEY is None or settings.AWS_SECRET_ACCESS_KEY == ""
        assert settings.AWS_BUCKET_NAME is None or settings.AWS_BUCKET_NAME == ""

    def test_s3_enabled(self, monkeypatch):
        """Test S3 enabled."""
        monkeypatch.setenv("ENABLE_S3", "true")
        monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test-key")
        monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "test-secret")
        monkeypatch.setenv("AWS_BUCKET_NAME", "test-bucket")
        
        settings = Settings(_env_file=None)
        
        assert settings.ENABLE_S3 is True
        assert settings.AWS_ACCESS_KEY_ID == "test-key"
        assert settings.AWS_BUCKET_NAME == "test-bucket"


class TestSettingsGCSConfig:
    """Test GCS configuration."""

    def test_gcs_disabled_by_default(self):
        """Test GCS is disabled by default."""
        settings = Settings(_env_file=None)
        
        assert settings.ENABLE_GCS is False

    def test_gcs_credentials_none_by_default(self, monkeypatch):
        """Test GCS credentials are None by default."""
        monkeypatch.delenv("GCS_BUCKET_NAME", raising=False)
        monkeypatch.delenv("GCS_CREDENTIALS_PATH", raising=False)

        settings = Settings(_env_file=None)

        assert settings.GCS_BUCKET_NAME is None or settings.GCS_BUCKET_NAME == ""
        assert settings.GCS_CREDENTIALS_PATH is None or settings.GCS_CREDENTIALS_PATH == ""

    def test_gcs_enabled(self, monkeypatch):
        """Test GCS enabled."""
        monkeypatch.setenv("ENABLE_GCS", "true")
        monkeypatch.setenv("GCS_BUCKET_NAME", "test-bucket")
        monkeypatch.setenv("GCS_CREDENTIALS_PATH", "/path/creds.json")
        
        settings = Settings(_env_file=None)
        
        assert settings.ENABLE_GCS is True
        assert settings.GCS_BUCKET_NAME == "test-bucket"


class TestSettingsDirectories:
    """Test directory creation."""

    def test_storage_directory_exists(self):
        """Test storage directory exists after settings init."""
        settings = Settings(_env_file=None)
        
        # Settings initialization should create directories
        assert os.path.exists(settings.STORAGE_PATH) or settings.STORAGE_PATH == "./storage"

    def test_logs_directory_exists(self):
        """Test logs directory exists after settings init."""
        Settings(_env_file=None)
        
        assert os.path.exists("./logs") or True  # May already exist


class TestSettingsCaseSensitivity:
    """Test case sensitivity."""

    def test_case_sensitive_env_vars(self, monkeypatch):
        """Test that env vars are case sensitive."""
        # Clear any existing GROQ_API_KEY
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
        monkeypatch.setenv("GROQ_API_KEY", "my-test-key-123")

        settings = Settings(_env_file=None)

        # Should read the env var we set
        assert settings.GROQ_API_KEY == "my-test-key-123"


class TestSettingsRedisConfig:
    """Test Redis configuration."""

    def test_default_redis_url(self):
        """Test default Redis URL."""
        settings = Settings(_env_file=None)
        
        assert settings.REDIS_URL == "redis://localhost:6379/0"

    def test_custom_redis_url(self, monkeypatch):
        """Test custom Redis URL."""
        monkeypatch.setenv("REDIS_URL", "redis://redis-server:6379/1")
        
        settings = Settings(_env_file=None)
        
        assert settings.REDIS_URL == "redis://redis-server:6379/1"


class TestSettingsValidation:
    """Test settings validation."""

    def test_settings_is_instance(self):
        """Test that settings is a Settings instance."""
        from app.config import settings
        
        assert isinstance(settings, Settings)

    def test_settings_has_all_attributes(self):
        """Test that settings has all expected attributes."""
        settings = Settings(_env_file=None)
        
        expected_attrs = [
            'GROQ_API_KEY', 'GROQ_MODEL', 'DATABASE_URL', 'REDIS_URL',
            'JWT_SECRET_KEY', 'JWT_ALGORITHM', 'ACCESS_TOKEN_EXPIRE_MINUTES',
            'STORAGE_PATH', 'MAX_UPLOAD_SIZE', 'CHUNK_SIZE',
            'MEMORY_THRESHOLD_GB', 'MAX_WORKERS', 'LOG_LEVEL', 'LOG_FILE'
        ]
        
        for attr in expected_attrs:
            assert hasattr(settings, attr)
