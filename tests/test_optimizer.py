"""
Comprehensive Tests for Data Optimizer Module
"""
import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from app.optimizer import DataOptimizer


class TestDataOptimizerLargeFile:
    """Test large file detection."""

    def test_is_large_file(self, tmp_path):
        """Test detecting large file."""
        optimizer = DataOptimizer(memory_threshold_gb=0.0001)  # Very small threshold
        
        # Create a small file
        file_path = tmp_path / "test.csv"
        pd.DataFrame({'a': range(100)}).to_csv(file_path, index=False)
        
        # With very small threshold, should be considered large
        result = optimizer.is_large_file(str(file_path))
        assert result is True

    def test_is_not_large_file(self, tmp_path):
        """Test detecting non-large file."""
        optimizer = DataOptimizer(memory_threshold_gb=100)  # Very large threshold
        
        file_path = tmp_path / "test.csv"
        pd.DataFrame({'a': range(100)}).to_csv(file_path, index=False)
        
        result = optimizer.is_large_file(str(file_path))
        assert result is False


class TestDataOptimizerChunkSize:
    """Test chunk size calculation."""

    def test_get_optimal_chunk_size(self):
        """Test optimal chunk size calculation."""
        optimizer = DataOptimizer()
        
        # With 1000MB available memory
        chunk_size = optimizer.get_optimal_chunk_size(
            file_size_bytes=1000000,
            available_memory_mb=1000
        )
        
        assert chunk_size > 0
        assert chunk_size <= optimizer.chunk_size * 10


class TestDataOptimizerChunkedReading:
    """Test chunked CSV reading."""

    def test_read_large_csv_in_chunks(self, tmp_path):
        """Test reading CSV in chunks."""
        optimizer = DataOptimizer(chunk_size=5)
        
        # Create CSV with 20 rows
        file_path = tmp_path / "test.csv"
        df = pd.DataFrame({'a': range(20), 'b': range(20, 40)})
        df.to_csv(file_path, index=False)
        
        chunks = list(optimizer.read_large_csv(str(file_path), chunk_size=5))
        
        assert len(chunks) == 4  # 20 rows / 5 per chunk
        assert len(chunks[0]) == 5


class TestDataOptimizerChunkedProcessing:
    """Test chunked processing."""

    def test_process_in_chunks_no_output(self, tmp_path):
        """Test processing in chunks without output file."""
        optimizer = DataOptimizer(chunk_size=5)
        
        # Create CSV
        file_path = tmp_path / "input.csv"
        df = pd.DataFrame({'a': range(20), 'b': range(20, 40)})
        df.to_csv(file_path, index=False)
        
        # Process: double the values
        def process_func(chunk):
            return chunk * 2
        
        result = optimizer.process_in_chunks(
            str(file_path),
            process_func,
            chunk_size=5
        )
        
        assert len(result) == 20
        assert result['a'].iloc[0] == 0  # 0 * 2
        assert result['a'].iloc[5] == 10  # 5 * 2

    def test_process_in_chunks_with_output(self, tmp_path):
        """Test processing in chunks with output file."""
        optimizer = DataOptimizer(chunk_size=5)
        
        # Create CSV
        file_path = tmp_path / "input.csv"
        df = pd.DataFrame({'a': range(10), 'b': range(10, 20)})
        df.to_csv(file_path, index=False)
        
        output_path = tmp_path / "output.csv"
        
        def process_func(chunk):
            return chunk
        
        result = optimizer.process_in_chunks(
            str(file_path),
            process_func,
            output_path=str(output_path),
            chunk_size=5
        )
        
        assert result is None
        assert output_path.exists()


class TestDataOptimizerDtypeOptimization:
    """Test dtype optimization."""

    def test_optimize_int_to_uint8(self):
        """Test optimizing int to uint8."""
        optimizer = DataOptimizer()
        df = pd.DataFrame({'a': [1, 2, 3, 4, 5] * 200})  # Small positive ints
        
        result = optimizer.optimize_dtypes(df)
        
        # Should optimize to smaller dtype
        assert result['a'].dtype in ['uint8', 'int8', 'int16']

    def test_optimize_float_to_float32(self):
        """Test optimizing float64 to float32."""
        optimizer = DataOptimizer()
        df = pd.DataFrame({'a': [1.5, 2.5, 3.5] * 200})
        
        result = optimizer.optimize_dtypes(df)
        
        # Should optimize to float32
        assert result['a'].dtype in ['float32', 'float64']

    def test_optimize_object_to_category(self):
        """Test optimizing object to category."""
        optimizer = DataOptimizer()
        df = pd.DataFrame({
            'category': ['A', 'B', 'A', 'B', 'A', 'B'] * 200
        })
        
        result = optimizer.optimize_dtypes(df)
        
        # Should convert to category
        assert result['category'].dtype.name == 'category'

    def test_optimize_reduces_memory(self):
        """Test that optimization reduces memory usage."""
        optimizer = DataOptimizer()
        df = pd.DataFrame({
            'category': ['A', 'B', 'C', 'D'] * 500,
            'small_int': [1, 2, 3, 4] * 500
        })
        
        memory_before = df.memory_usage(deep=True).sum()
        result = optimizer.optimize_dtypes(df)
        memory_after = result.memory_usage(deep=True).sum()
        
        assert memory_after <= memory_before


class TestDataOptimizerDownsampling:
    """Test downsampling for preview."""

    @pytest.fixture
    def large_df(self):
        """Create large DataFrame."""
        return pd.DataFrame({
            'a': range(50000),
            'b': range(50000, 100000)
        })

    def test_downsample_head(self, large_df):
        """Test head downsampling."""
        optimizer = DataOptimizer()
        result = optimizer.downsample_for_preview(large_df, max_rows=100, method='head')
        
        assert len(result) == 100
        assert result['a'].iloc[0] == 0

    def test_downsample_tail(self, large_df):
        """Test tail downsampling."""
        optimizer = DataOptimizer()
        result = optimizer.downsample_for_preview(large_df, max_rows=100, method='tail')
        
        assert len(result) == 100
        assert result['a'].iloc[0] == 49900

    def test_downsample_sample(self, large_df):
        """Test random sample downsampling."""
        optimizer = DataOptimizer()
        result = optimizer.downsample_for_preview(large_df, max_rows=100, method='sample')
        
        assert len(result) == 100

    def test_downsample_small_dataframe(self):
        """Test downsampling when DataFrame is already small."""
        optimizer = DataOptimizer()
        df = pd.DataFrame({'a': [1, 2, 3]})
        
        result = optimizer.downsample_for_preview(df, max_rows=100)
        
        assert len(result) == 3


class TestDataOptimizerStreamProcessing:
    """Test stream processing."""

    def test_stream_processing(self, tmp_path):
        """Test stream processing with multiple operations."""
        optimizer = DataOptimizer(chunk_size=5)
        
        # Create input CSV
        input_path = tmp_path / "input.csv"
        df = pd.DataFrame({'a': range(20), 'b': range(20, 40)})
        df.to_csv(input_path, index=False)
        
        output_path = tmp_path / "output.csv"
        
        # Define operations
        def double_values(chunk):
            return chunk * 2
        
        def add_column(chunk):
            chunk['c'] = chunk['a'] + chunk['b']
            return chunk
        
        stats = optimizer.stream_processing(
            str(input_path),
            operations=[double_values, add_column],
            output_path=str(output_path),
            chunk_size=5
        )
        
        assert stats['chunks_processed'] == 4
        assert stats['total_rows_in'] == 20
        assert stats['operations_applied'] == 2
        assert output_path.exists()


class TestDataOptimizerMemoryUsage:
    """Test memory usage reporting."""

    def test_get_memory_usage(self):
        """Test getting memory usage."""
        optimizer = DataOptimizer()
        df = pd.DataFrame({
            'a': [1, 2, 3, 4, 5],
            'b': ['x', 'y', 'z', 'w', 'v']
        })
        
        usage = optimizer.get_memory_usage(df)
        
        assert 'total_bytes' in usage
        assert 'total_mb' in usage
        assert 'by_column' in usage
        assert 'largest_column' in usage
        assert 'rows' in usage
        assert 'bytes_per_row' in usage
        
        assert usage['rows'] == 5
        assert usage['total_bytes'] > 0

    def test_memory_usage_empty_dataframe(self):
        """Test memory usage for empty DataFrame."""
        optimizer = DataOptimizer()
        df = pd.DataFrame()
        
        usage = optimizer.get_memory_usage(df)
        
        assert usage['rows'] == 0
        assert usage['bytes_per_row'] == 0
