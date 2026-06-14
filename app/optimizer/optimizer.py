"""
Optimizer Module - Memory optimization, chunked processing, streaming for large files
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Callable, Generator
from pathlib import Path
from app.utils import logger
from app.config import settings


class DataOptimizer:
    """Optimize data processing for large files."""
    
    def __init__(self, chunk_size: int = None, memory_threshold_gb: float = None):
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.memory_threshold_gb = memory_threshold_gb or settings.MEMORY_THRESHOLD_GB
    
    def is_large_file(self, file_path: str) -> bool:
        """Check if file exceeds memory threshold."""
        file_size_gb = Path(file_path).stat().st_size / (1024 ** 3)
        return file_size_gb > self.memory_threshold_gb
    
    def get_optimal_chunk_size(self, file_size_bytes: int, available_memory_mb: int = None) -> int:
        """Calculate optimal chunk size based on file size and available memory."""
        if available_memory_mb is None:
            import psutil
            available_memory_mb = psutil.virtual_memory().available / (1024 * 1024)
        
        # Use 10% of available memory per chunk
        target_chunk_mb = max(10, available_memory_mb * 0.1)
        
        # Estimate row size (assume 1KB per row as default)
        estimated_row_size = 1024
        optimal_chunks = int((target_chunk_mb * 1024 * 1024) / estimated_row_size)
        
        return max(1000, min(optimal_chunks, self.chunk_size * 10))
    
    def read_large_csv(
        self,
        file_path: str,
        chunk_size: int = None,
        **read_kwargs,
    ) -> Generator[pd.DataFrame, None, None]:
        """
        Read large CSV file in chunks.
        
        Yields:
            DataFrame chunks
        """
        chunk_size = chunk_size or self.chunk_size
        
        logger.info(f"Reading large CSV in chunks: {file_path} (chunk_size={chunk_size})")
        
        for chunk in pd.read_csv(file_path, chunksize=chunk_size, **read_kwargs):
            yield chunk
    
    def process_in_chunks(
        self,
        file_path: str,
        process_func: Callable[[pd.DataFrame], pd.DataFrame],
        output_path: str = None,
        chunk_size: int = None,
        **read_kwargs,
    ) -> Optional[pd.DataFrame]:
        """
        Process a large file in chunks and optionally save results.
        
        Args:
            file_path: Input file path
            process_func: Function to apply to each chunk
            output_path: Output file path (if None, returns combined result)
            chunk_size: Rows per chunk
            read_kwargs: Additional pandas read arguments
            
        Returns:
            Combined DataFrame if output_path is None
        """
        chunk_size = chunk_size or self.chunk_size
        results = []
        total_rows = 0
        
        logger.info(f"Processing file in chunks: {file_path}")
        
        for i, chunk in enumerate(self.read_large_csv(file_path, chunk_size, **read_kwargs)):
            # Process chunk
            processed = process_func(chunk)
            
            if output_path:
                # Write to file incrementally
                mode = 'w' if i == 0 else 'a'
                header = i == 0
                processed.to_csv(
                    output_path,
                    mode=mode,
                    header=header,
                    index=False,
                )
            else:
                results.append(processed)
            
            total_rows += len(processed)
            logger.info(f"Processed chunk {i+1}, total rows: {total_rows}")
        
        if output_path:
            logger.info(f"Output written to: {output_path}")
            return None
        else:
            return pd.concat(results, ignore_index=True)
    
    def optimize_dtypes(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Optimize DataFrame dtypes to reduce memory usage.
        
        Returns:
            DataFrame with optimized dtypes
        """
        result = df.copy()
        memory_before = df.memory_usage(deep=True).sum()
        
        # Optimize numeric columns
        for col in result.select_dtypes(include=['int', 'float']).columns:
            col_min = result[col].min()
            col_max = result[col].max()
            
            # Integer optimization
            if str(result[col].dtype).startswith('int') or result[col].dtype == np.float64:
                if result[col].isna().all():
                    continue
                    
                # Check if float is actually integer
                if result[col].dropna().apply(lambda x: x.is_integer()).all():
                    if col_min >= 0:
                        if col_max <= 255:
                            result[col] = result[col].astype('uint8')
                        elif col_max <= 65535:
                            result[col] = result[col].astype('uint16')
                        elif col_max <= 4294967295:
                            result[col] = result[col].astype('uint32')
                        else:
                            result[col] = result[col].astype('uint64')
                    else:
                        if col_min >= -128 and col_max <= 127:
                            result[col] = result[col].astype('int8')
                        elif col_min >= -32768 and col_max <= 32767:
                            result[col] = result[col].astype('int16')
                        elif col_min >= -2147483648 and col_max <= 2147483647:
                            result[col] = result[col].astype('int32')
                        else:
                            result[col] = result[col].astype('int64')
            
            # Float optimization
            elif str(result[col].dtype).startswith('float'):
                if col_min >= -3.4e38 and col_max <= 3.4e38:
                    result[col] = result[col].astype('float32')
        
        # Optimize object columns to category
        for col in result.select_dtypes(include=['object']).columns:
            unique_ratio = result[col].nunique() / len(result)
            if unique_ratio < 0.5 and len(result) > 1000:
                result[col] = result[col].astype('category')
        
        memory_after = result.memory_usage(deep=True).sum()
        reduction = (1 - memory_after / memory_before) * 100 if memory_before > 0 else 0
        
        logger.info(
            f"Memory optimized: {memory_before/1024/1024:.2f}MB -> {memory_after/1024/1024:.2f}MB "
            f"({reduction:.1f}% reduction)"
        )
        
        return result
    
    def downsample_for_preview(
        self,
        df: pd.DataFrame,
        max_rows: int = 10000,
        method: str = 'head',
    ) -> pd.DataFrame:
        """
        Downsample DataFrame for preview/analysis.
        
        Args:
            df: Input DataFrame
            max_rows: Maximum rows in output
            method: 'head', 'tail', 'sample', 'stratified'
            
        Returns:
            Downsampled DataFrame
        """
        if len(df) <= max_rows:
            return df
        
        logger.info(f"Downsampling from {len(df)} to {max_rows} rows using {method}")
        
        if method == 'head':
            return df.head(max_rows)
        elif method == 'tail':
            return df.tail(max_rows)
        elif method == 'sample':
            return df.sample(n=max_rows, random_state=42)
        elif method == 'stratified':
            # Find a suitable column for stratification
            for col in df.select_dtypes(include=['object', 'category']).columns:
                if df[col].nunique() < max_rows / 10:
                    return df.groupby(col, group_keys=False).apply(
                        lambda x: x.sample(n=max(1, int(len(x) * max_rows / len(df))), random_state=42)
                    )
            # Fallback to random sample
            return df.sample(n=max_rows, random_state=42)
        else:
            return df.head(max_rows)
    
    def stream_processing(
        self,
        file_path: str,
        operations: List[Callable[[pd.DataFrame], pd.DataFrame]],
        output_path: str,
        chunk_size: int = None,
    ) -> Dict[str, Any]:
        """
        Stream process a file through multiple operations.
        
        Args:
            file_path: Input file path
            operations: List of functions to apply in sequence
            output_path: Output file path
            chunk_size: Rows per chunk
            
        Returns:
            Processing statistics
        """
        chunk_size = chunk_size or self.chunk_size
        stats = {
            "chunks_processed": 0,
            "total_rows_in": 0,
            "total_rows_out": 0,
            "operations_applied": len(operations),
        }
        
        logger.info(f"Stream processing: {file_path} -> {output_path}")
        
        for i, chunk in enumerate(self.read_large_csv(file_path, chunk_size)):
            # Apply all operations in sequence
            for op in operations:
                chunk = op(chunk)
            
            # Write output
            mode = 'w' if i == 0 else 'a'
            header = i == 0
            chunk.to_csv(output_path, mode=mode, header=header, index=False)
            
            stats["chunks_processed"] += 1
            stats["total_rows_in"] += len(chunk)
            stats["total_rows_out"] += len(chunk)
        
        logger.info(f"Stream processing complete: {stats}")
        return stats
    
    def get_memory_usage(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get detailed memory usage of DataFrame."""
        memory_by_column = df.memory_usage(deep=True)
        total_memory = memory_by_column.sum()
        
        return {
            "total_bytes": int(total_memory),
            "total_mb": float(total_memory / (1024 * 1024)),
            "by_column": {col: int(mem) for col, mem in memory_by_column.items()},
            "largest_column": memory_by_column.idxmax(),
            "rows": len(df),
            "bytes_per_row": int(total_memory / len(df)) if len(df) > 0 else 0,
        }


# Global optimizer instance
data_optimizer = DataOptimizer()
