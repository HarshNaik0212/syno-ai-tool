"""
I/O Module - File handling, multi-file operations, cloud export
"""
import pandas as pd
import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import uuid
from app.utils import logger, generate_file_id, detect_file_format
from app.utils.exceptions import DataUploadException, ExportException
from app.config import settings


class DataManager:
    """Handle data I/O operations."""
    
    SUPPORTED_FORMATS = ['csv', 'parquet', 'excel', 'json']
    
    def __init__(self, storage_path: str = None):
        self.storage_path = Path(storage_path or settings.STORAGE_PATH)
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    async def load_file(self, file_path: str, format: str = None) -> pd.DataFrame:
        """
        Load a file into DataFrame.
        
        Args:
            file_path: Path to the file
            format: File format (auto-detected if None)
            
        Returns:
            Loaded DataFrame
        """
        path = Path(file_path)
        
        if not path.exists():
            raise DataUploadException(f"File not found: {file_path}")
        
        if format is None:
            format = detect_file_format(str(path))
        
        logger.info(f"Loading file: {file_path} (format: {format})")
        
        try:
            if format == 'csv':
                # Try different encodings
                for encoding in ['utf-8', 'latin-1', 'cp1252']:
                    try:
                        df = pd.read_csv(path, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    df = pd.read_csv(path, encoding='utf-8', errors='replace')
                    
            elif format == 'parquet':
                df = pd.read_parquet(path)
                
            elif format == 'excel':
                df = pd.read_excel(path)
                
            elif format == 'json':
                df = pd.read_json(path)
                
            else:
                raise DataUploadException(f"Unsupported format: {format}")
            
            logger.info(f"Loaded DataFrame: {df.shape}")
            return df
            
        except Exception as e:
            raise DataUploadException(f"Failed to load file: {e}")
    
    async def save_file(
        self,
        df: pd.DataFrame,
        filename: str = None,
        format: str = 'csv',
        session_id: str = None,
    ) -> Tuple[str, str]:
        """
        Save DataFrame to file.
        
        Args:
            df: DataFrame to save
            filename: Output filename (auto-generated if None)
            format: Output format
            session_id: Session ID for organizing storage
            
        Returns:
            Tuple of (file_id, file_path)
        """
        file_id = filename or generate_file_id()
        
        if session_id:
            output_dir = self.storage_path / session_id
            output_dir.mkdir(parents=True, exist_ok=True)
        else:
            output_dir = self.storage_path
        
        file_path = output_dir / f"{file_id}.{format}"
        
        logger.info(f"Saving DataFrame to: {file_path}")
        
        try:
            if format == 'csv':
                df.to_csv(file_path, index=False)
            elif format == 'parquet':
                df.to_parquet(file_path, index=False)
            elif format == 'excel':
                df.to_excel(file_path, index=False)
            elif format == 'json':
                df.to_json(file_path, orient='records', lines=False)
            else:
                raise ExportException(f"Unsupported format: {format}")
            
            logger.info(f"Saved file: {file_path} ({df.shape})")
            return file_id, str(file_path)
            
        except Exception as e:
            raise ExportException(f"Failed to save file: {e}")
    
    async def convert_format(
        self,
        input_path: str,
        output_format: str,
        output_path: str = None,
    ) -> str:
        """
        Convert file from one format to another.
        
        Returns:
            Output file path
        """
        df = await self.load_file(input_path)
        
        if output_path is None:
            input_name = Path(input_path).stem
            output_path = str(Path(input_path).parent / f"{input_name}.{output_format}")
        
        await self.save_file(df, Path(output_path).stem, output_format)
        
        logger.info(f"Converted: {input_path} -> {output_path}")
        return output_path
    
    async def merge_files(
        self,
        file_paths: List[str],
        how: str = 'concat',
        on: str = None,
    ) -> pd.DataFrame:
        """
        Merge/concatenate multiple files.
        
        Args:
            file_paths: List of file paths
            how: 'concat' or 'join'
            on: Column to join on (for join operation)
            
        Returns:
            Merged DataFrame
        """
        if not file_paths:
            raise DataUploadException("No files provided for merge")
        
        logger.info(f"Merging {len(file_paths)} files using {how}")
        
        # Load all files
        dataframes = []
        for fp in file_paths:
            df = await self.load_file(fp)
            dataframes.append(df)
        
        if how == 'concat':
            # Check compatible columns
            all_columns = set()
            for df in dataframes:
                all_columns.update(df.columns)
            
            # Align columns
            aligned_dfs = []
            for df in dataframes:
                for col in all_columns:
                    if col not in df.columns:
                        df[col] = None
                aligned_dfs.append(df)
            
            result = pd.concat(aligned_dfs, ignore_index=True)
            
        elif how == 'join':
            if len(dataframes) < 2:
                raise DataUploadException("Join requires at least 2 files")
            
            result = dataframes[0]
            for df in dataframes[1:]:
                result = result.merge(df, on=on, how='inner')
        else:
            raise DataUploadException(f"Unknown merge type: {how}")
        
        logger.info(f"Merged result: {result.shape}")
        return result
    
    async def upload_files(
        self,
        files: List[Tuple[str, bytes]],  # List of (filename, content)
        session_id: str,
    ) -> List[Dict[str, Any]]:
        """
        Upload multiple files.
        
        Args:
            files: List of (filename, content) tuples
            session_id: Session ID
            
        Returns:
            List of file metadata
        """
        session_dir = self.storage_path / session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        
        uploaded = []
        
        for filename, content in files:
            file_id = generate_file_id()
            ext = Path(filename).suffix.lower().replace('.', '')
            file_path = session_dir / f"{file_id}.{ext}"
            
            # Write content
            with open(file_path, 'wb') as f:
                f.write(content)
            
            # Load to get metadata
            df = await self.load_file(str(file_path))
            
            metadata = {
                "file_id": file_id,
                "original_name": filename,
                "file_path": str(file_path),
                "format": ext,
                "rows": len(df),
                "columns": len(df.columns),
                "column_names": list(df.columns),
                "size_bytes": Path(file_path).stat().st_size,
                "uploaded_at": datetime.utcnow().isoformat(),
            }
            
            uploaded.append(metadata)
            logger.info(f"Uploaded: {filename} -> {file_id}")
        
        return uploaded
    
    async def export_to_s3(
        self,
        df: pd.DataFrame,
        bucket: str,
        key: str,
        format: str = 'csv',
    ) -> str:
        """Export DataFrame to S3."""
        try:
            import boto3
            from io import BytesIO
            
            s3_client = boto3.client('s3')
            
            # Create buffer
            buffer = BytesIO()
            
            if format == 'csv':
                df.to_csv(buffer, index=False)
            elif format == 'parquet':
                df.to_parquet(buffer, index=False)
            elif format == 'json':
                df.to_json(buffer, orient='records')
            
            buffer.seek(0)
            
            # Upload
            s3_client.put_object(Bucket=bucket, Key=key, Body=buffer.getvalue())
            
            s3_path = f"s3://{bucket}/{key}"
            logger.info(f"Exported to S3: {s3_path}")
            return s3_path
            
        except ImportError:
            raise ExportException("boto3 not installed")
        except Exception as e:
            raise ExportException(f"S3 export failed: {e}")
    
    async def export_to_gcs(
        self,
        df: pd.DataFrame,
        bucket: str,
        blob_name: str,
        format: str = 'csv',
        credentials_path: str = None,
    ) -> str:
        """Export DataFrame to Google Cloud Storage."""
        try:
            from google.cloud import storage
            from io import BytesIO
            
            client = storage.Client.from_service_account_json(
                credentials_path
            ) if credentials_path else storage.Client()
            
            bucket_obj = client.bucket(bucket)
            blob = bucket_obj.blob(blob_name)
            
            # Create buffer
            buffer = BytesIO()
            
            if format == 'csv':
                df.to_csv(buffer, index=False)
            elif format == 'parquet':
                df.to_parquet(buffer, index=False)
            
            buffer.seek(0)
            
            # Upload
            blob.upload_from_file(buffer, content_type='text/csv' if format == 'csv' else 'application/parquet')
            
            gcs_path = f"gs://{bucket}/{blob_name}"
            logger.info(f"Exported to GCS: {gcs_path}")
            return gcs_path
            
        except ImportError:
            raise ExportException("google-cloud-storage not installed")
        except Exception as e:
            raise ExportException(f"GCS export failed: {e}")
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """Get file information."""
        path = Path(file_path)
        
        if not path.exists():
            return {"error": "File not found"}
        
        return {
            "path": str(path),
            "name": path.name,
            "size_bytes": path.stat().st_size,
            "size_mb": path.stat().st_size / (1024 * 1024),
            "format": path.suffix.replace('.', ''),
            "created_at": datetime.fromtimestamp(path.stat().st_ctime).isoformat(),
            "modified_at": datetime.fromtimestamp(path.stat().st_mtime).isoformat(),
        }
    
    async def cleanup_session(self, session_id: str):
        """Clean up session files."""
        session_dir = self.storage_path / session_id
        if session_dir.exists():
            import shutil
            shutil.rmtree(session_dir)
            logger.info(f"Cleaned up session: {session_id}")


# Global data manager instance
data_manager = DataManager()
