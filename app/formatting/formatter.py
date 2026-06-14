"""
Data Formatting Module
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Callable
from app.utils import logger
from app.utils.exceptions import DataFormatException


class DataFormatter:
    """Format and transform datasets."""
    
    def rename_column(
        self,
        df: pd.DataFrame,
        old_name: str,
        new_name: str,
    ) -> pd.DataFrame:
        """Rename a column."""
        result_df = df.copy()
        
        if old_name not in result_df.columns:
            raise DataFormatException(f"Column '{old_name}' not found")
        
        result_df = result_df.rename(columns={old_name: new_name})
        logger.info(f"Renamed column: {old_name} -> {new_name}")
        
        return result_df
    
    def rename_columns(
        self,
        df: pd.DataFrame,
        mapping: Dict[str, str],
    ) -> pd.DataFrame:
        """Rename multiple columns."""
        result_df = df.copy()
        
        valid_mapping = {k: v for k, v in mapping.items() if k in result_df.columns}
        invalid = set(mapping.keys()) - set(result_df.columns)
        
        if invalid:
            logger.warning(f"Columns not found: {invalid}")
        
        result_df = result_df.rename(columns=valid_mapping)
        logger.info(f"Renamed {len(valid_mapping)} columns")
        
        return result_df
    
    def reorder_columns(
        self,
        df: pd.DataFrame,
        column_order: List[str],
    ) -> pd.DataFrame:
        """Reorder columns according to specified order."""
        result_df = df.copy()
        
        # Validate all columns exist
        missing = set(column_order) - set(result_df.columns)
        if missing:
            raise DataFormatException(f"Columns not found: {missing}")
        
        result_df = result_df[column_order]
        logger.info(f"Reordered columns: {column_order}")
        
        return result_df
    
    def select_columns(
        self,
        df: pd.DataFrame,
        columns: List[str],
    ) -> pd.DataFrame:
        """Select only specified columns."""
        result_df = df.copy()
        
        missing = set(columns) - set(result_df.columns)
        if missing:
            raise DataFormatException(f"Columns not found: {missing}")
        
        result_df = result_df[columns]
        logger.info(f"Selected {len(columns)} columns")
        
        return result_df
    
    def drop_columns(
        self,
        df: pd.DataFrame,
        columns: List[str],
    ) -> pd.DataFrame:
        """Drop specified columns."""
        result_df = df.copy()
        
        existing = [c for c in columns if c in result_df.columns]
        result_df = result_df.drop(columns=existing, errors='ignore')
        logger.info(f"Dropped {len(existing)} columns")
        
        return result_df
    
    def change_type(
        self,
        df: pd.DataFrame,
        column: str,
        dtype: str,
    ) -> pd.DataFrame:
        """Change column data type."""
        result_df = df.copy()
        
        if column not in result_df.columns:
            raise DataFormatException(f"Column '{column}' not found")
        
        type_mapping = {
            "int": "int64",
            "float": "float64",
            "str": "object",
            "string": "object",
            "datetime": "datetime64[ns]",
            "date": "datetime64[ns]",
            "bool": "bool",
            "category": "category",
        }
        
        target_dtype = type_mapping.get(dtype.lower(), dtype)
        
        try:
            if dtype.lower() in ["datetime", "date"]:
                result_df[column] = pd.to_datetime(result_df[column])
            else:
                result_df[column] = result_df[column].astype(target_dtype)
            logger.info(f"Changed type of '{column}' to {dtype}")
        except Exception as e:
            raise DataFormatException(f"Cannot convert '{column}' to {dtype}: {e}")
        
        return result_df
    
    def normalize(
        self,
        df: pd.DataFrame,
        columns: List[str] = None,
        method: str = "minmax",
    ) -> pd.DataFrame:
        """
        Normalize numeric columns.
        
        Args:
            df: Input DataFrame
            columns: Columns to normalize (None = all numeric)
            method: 'minmax', 'zscore', 'robust'
        """
        result_df = df.copy()
        
        if columns is None:
            columns = result_df.select_dtypes(include=[np.number]).columns.tolist()
        
        for col in columns:
            if col not in result_df.columns:
                continue
            
            if method == "minmax":
                min_val = result_df[col].min()
                max_val = result_df[col].max()
                if max_val - min_val > 0:
                    result_df[col] = (result_df[col] - min_val) / (max_val - min_val)
                    
            elif method == "zscore":
                mean = result_df[col].mean()
                std = result_df[col].std()
                if std > 0:
                    result_df[col] = (result_df[col] - mean) / std
                    
            elif method == "robust":
                median = result_df[col].median()
                iqr = result_df[col].quantile(0.75) - result_df[col].quantile(0.25)
                if iqr > 0:
                    result_df[col] = (result_df[col] - median) / iqr
        
        logger.info(f"Normalized {len(columns)} columns using {method}")
        return result_df
    
    def encode(
        self,
        df: pd.DataFrame,
        columns: List[str] = None,
        method: str = "onehot",
    ) -> pd.DataFrame:
        """
        Encode categorical columns.
        
        Args:
            df: Input DataFrame
            columns: Columns to encode (None = all object/category)
            method: 'onehot', 'label', 'frequency'
        """
        result_df = df.copy()
        
        if columns is None:
            columns = result_df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        for col in columns:
            if col not in result_df.columns:
                continue
            
            if method == "onehot":
                dummies = pd.get_dummies(result_df[col], prefix=col, drop_first=True)
                result_df = pd.concat([result_df.drop(columns=[col]), dummies], axis=1)
                
            elif method == "label":
                result_df[col] = result_df[col].astype('category').cat.codes
                
            elif method == "frequency":
                freq_map = result_df[col].value_counts().to_dict()
                result_df[col] = result_df[col].map(freq_map)
        
        logger.info(f"Encoded {len(columns)} columns using {method}")
        return result_df
    
    def scale(
        self,
        df: pd.DataFrame,
        columns: List[str] = None,
        method: str = "standard",
    ) -> pd.DataFrame:
        """Scale numeric columns."""
        return self.normalize(df, columns, method)
    
    def apply_function(
        self,
        df: pd.DataFrame,
        column: str,
        func: Callable,
        new_column: str = None,
    ) -> pd.DataFrame:
        """Apply a function to a column."""
        result_df = df.copy()
        
        if column not in result_df.columns:
            raise DataFormatException(f"Column '{column}' not found")
        
        target_col = new_column or column
        result_df[target_col] = result_df[column].apply(func)
        
        logger.info(f"Applied function to '{column}' -> '{target_col}'")
        return result_df
    
    def bin_column(
        self,
        df: pd.DataFrame,
        column: str,
        bins: int = 5,
        labels: List[str] = None,
        new_column: str = None,
    ) -> pd.DataFrame:
        """Bin a numeric column into categories."""
        result_df = df.copy()
        
        if column not in result_df.columns:
            raise DataFormatException(f"Column '{column}' not found")
        
        target_col = new_column or f"{column}_binned"
        
        result_df[target_col] = pd.cut(
            result_df[column],
            bins=bins,
            labels=labels,
        )
        
        logger.info(f"Binned '{column}' into {bins} categories")
        return result_df
    
    def get_schema(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get DataFrame schema information."""
        schema = {
            "columns": [],
            "dtypes": {},
            "nullable": {},
            "sample_values": {},
        }
        
        for col in df.columns:
            schema["columns"].append(col)
            schema["dtypes"][col] = str(df[col].dtype)
            schema["nullable"][col] = bool(df[col].isnull().any())
            
            sample = df[col].dropna().head(3).tolist()
            schema["sample_values"][col] = sample
        
        return schema
