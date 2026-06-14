"""
Data Cleaning Module
"""
import pandas as pd
import numpy as np
from typing import List, Optional, Tuple, Dict, Any
from app.utils import logger
from app.utils.exceptions import DataCleaningException


class DataCleaner:
    """Clean datasets by handling nulls, duplicates, and outliers."""
    
    def remove_nulls(
        self,
        df: pd.DataFrame,
        strategy: str = "drop",
        columns: List[str] = None,
        fill_value: Any = None,
    ) -> pd.DataFrame:
        """
        Remove or impute null values.
        
        Args:
            df: Input DataFrame
            strategy: 'drop', 'mean', 'median', 'mode', 'ffill', 'bfill', or 'constant'
            columns: Specific columns to process (None = all)
            fill_value: Value to use for 'constant' strategy
            
        Returns:
            Cleaned DataFrame
        """
        result_df = df.copy()
        target_cols = columns or result_df.columns.tolist()
        
        if strategy == "drop":
            result_df = result_df.dropna(subset=target_cols)
            logger.info(f"Dropped rows with nulls. New shape: {result_df.shape}")
            
        elif strategy == "mean":
            for col in target_cols:
                if result_df[col].dtype in [np.float64, np.int64, float, int]:
                    result_df[col] = result_df[col].fillna(result_df[col].mean())
                    
        elif strategy == "median":
            for col in target_cols:
                if result_df[col].dtype in [np.float64, np.int64, float, int]:
                    result_df[col] = result_df[col].fillna(result_df[col].median())
                    
        elif strategy == "mode":
            for col in target_cols:
                result_df[col] = result_df[col].fillna(result_df[col].mode()[0] if len(result_df[col].mode()) > 0 else None)
                    
        elif strategy == "ffill":
            result_df = result_df.ffill()
            
        elif strategy == "bfill":
            result_df = result_df.bfill()
            
        elif strategy == "constant":
            result_df = result_df.fillna(fill_value)
        
        null_count_before = df.isnull().sum().sum()
        null_count_after = result_df.isnull().sum().sum()
        logger.info(f"Nulls: {null_count_before} -> {null_count_after}")
        
        return result_df
    
    def remove_duplicates(
        self,
        df: pd.DataFrame,
        columns: List[str] = None,
        keep: str = "first",
    ) -> pd.DataFrame:
        """
        Remove duplicate rows.
        
        Args:
            df: Input DataFrame
            columns: Columns to check for duplicates (None = all)
            keep: Which duplicate to keep ('first', 'last', False)
            
        Returns:
            DataFrame with duplicates removed
        """
        result_df = df.copy()
        initial_rows = len(result_df)
        
        result_df = result_df.drop_duplicates(subset=columns, keep=keep)
        
        duplicates_removed = initial_rows - len(result_df)
        logger.info(f"Removed {duplicates_removed} duplicate rows. New shape: {result_df.shape}")
        
        return result_df
    
    def remove_outliers(
        self,
        df: pd.DataFrame,
        method: str = "iqr",
        columns: List[str] = None,
        threshold: float = 1.5,
        z_threshold: float = 3.0,
    ) -> pd.DataFrame:
        """
        Remove outliers using IQR or Z-score method.
        
        Args:
            df: Input DataFrame
            method: 'iqr' or 'zscore'
            columns: Numeric columns to check (None = all numeric)
            threshold: IQR multiplier (default 1.5)
            z_threshold: Z-score threshold (default 3.0)
            
        Returns:
            DataFrame with outliers removed
        """
        result_df = df.copy()
        
        # Select numeric columns
        if columns:
            numeric_cols = [c for c in columns if c in result_df.columns]
        else:
            numeric_cols = result_df.select_dtypes(include=[np.number]).columns.tolist()
        
        mask = pd.Series(True, index=result_df.index)
        
        for col in numeric_cols:
            if method == "iqr":
                Q1 = result_df[col].quantile(0.25)
                Q3 = result_df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower = Q1 - threshold * IQR
                upper = Q3 + threshold * IQR
                col_mask = (result_df[col] >= lower) & (result_df[col] <= upper)
                
            elif method == "zscore":
                mean = result_df[col].mean()
                std = result_df[col].std()
                if std > 0:
                    z_scores = np.abs((result_df[col] - mean) / std)
                    col_mask = z_scores < z_threshold
                else:
                    col_mask = pd.Series(True, index=result_df.index)
            else:
                raise ValueError(f"Unknown outlier method: {method}")
            
            mask = mask & col_mask
            outliers_removed = (~col_mask).sum()
            logger.debug(f"Column {col}: removed {outliers_removed} outliers")
        
        result_df = result_df[mask].reset_index(drop=True)
        logger.info(f"Removed {(~mask).sum()} rows with outliers. New shape: {result_df.shape}")
        
        return result_df
    
    def detect_outliers(
        self,
        df: pd.DataFrame,
        method: str = "iqr",
        columns: List[str] = None,
    ) -> Dict[str, List[int]]:
        """
        Detect outlier indices without removing them.
        
        Returns:
            Dictionary mapping column names to lists of outlier indices
        """
        numeric_cols = columns or df.select_dtypes(include=[np.number]).columns.tolist()
        outlier_indices = {}
        
        for col in numeric_cols:
            if method == "iqr":
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower = Q1 - 1.5 * IQR
                upper = Q3 + 1.5 * IQR
                outliers = df[(df[col] < lower) | (df[col] > upper)].index.tolist()
            elif method == "zscore":
                mean = df[col].mean()
                std = df[col].std()
                if std > 0:
                    z_scores = np.abs((df[col] - mean) / std)
                    outliers = df[z_scores > 3.0].index.tolist()
                else:
                    outliers = []
            else:
                outliers = []
            
            if outliers:
                outlier_indices[col] = outliers
        
        return outlier_indices
    
    def get_cleaning_report(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate a data quality report.
        
        Returns:
            Dictionary with cleaning recommendations
        """
        report = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "null_summary": {},
            "duplicate_count": 0,
            "outlier_summary": {},
            "recommendations": [],
        }
        
        # Null analysis
        null_counts = df.isnull().sum()
        null_percentages = (null_counts / len(df) * 100).round(2)
        
        for col in df.columns:
            if null_counts[col] > 0:
                report["null_summary"][col] = {
                    "count": int(null_counts[col]),
                    "percentage": float(null_percentages[col]),
                }
                if null_percentages[col] > 50:
                    report["recommendations"].append(f"Consider dropping column '{col}' (>50% nulls)")
                elif null_percentages[col] > 10:
                    report["recommendations"].append(f"Consider imputation for column '{col}'")
        
        # Duplicate analysis
        report["duplicate_count"] = int(df.duplicated().sum())
        if report["duplicate_count"] > 0:
            report["recommendations"].append(f"Remove {report['duplicate_count']} duplicate rows")
        
        # Outlier analysis (numeric columns only)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            outliers = self.detect_outliers(df[[col]], method="iqr")
            if col in outliers:
                report["outlier_summary"][col] = len(outliers[col])
        
        return report
