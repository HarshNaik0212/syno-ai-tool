"""
Utility Functions
"""
import uuid
import hashlib
from pathlib import Path
from typing import Optional
import pandas as pd


def generate_file_id() -> str:
    """Generate a unique file ID."""
    return str(uuid.uuid4())


def generate_session_id() -> str:
    """Generate a unique session ID."""
    return str(uuid.uuid4())


def get_file_hash(file_path: str) -> str:
    """Generate MD5 hash of a file."""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def detect_file_format(file_path: str) -> str:
    """Detect file format from extension."""
    ext = Path(file_path).suffix.lower()
    format_map = {
        '.csv': 'csv',
        '.parquet': 'parquet',
        '.xlsx': 'excel',
        '.xls': 'excel',
        '.json': 'json',
    }
    return format_map.get(ext, 'unknown')


def get_file_size_mb(file_path: str) -> float:
    """Get file size in MB."""
    return Path(file_path).stat().st_size / (1024 * 1024)


def is_large_file(file_path: str, threshold_gb: float = 5.0) -> bool:
    """Check if file is considered large (>threshold GB)."""
    return get_file_size_mb(file_path) > (threshold_gb * 1024)


def safe_read_csv(file_path: str, nrows: Optional[int] = None) -> pd.DataFrame:
    """Safely read CSV with error handling."""
    try:
        return pd.read_csv(file_path, nrows=nrows)
    except UnicodeDecodeError:
        return pd.read_csv(file_path, nrows=nrows, encoding='latin-1')


def format_number(num: float) -> str:
    """Format large numbers with K/M/B suffixes."""
    if num >= 1e9:
        return f"{num/1e9:.2f}B"
    elif num >= 1e6:
        return f"{num/1e6:.2f}M"
    elif num >= 1e3:
        return f"{num/1e3:.2f}K"
    return f"{num:.2f}"
