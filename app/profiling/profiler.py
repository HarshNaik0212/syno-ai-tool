"""
Data Profiling Module - Generate summary statistics and data quality reports
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from app.utils import logger
from app.cleaning import DataCleaner, PIIFilter


class DataProfiler:
    """Generate comprehensive data profiles."""
    
    def __init__(self):
        self.cleaner = DataCleaner()
        self.pii_filter = PIIFilter()
    
    def profile(self, df: pd.DataFrame, sample_size: int = 10000) -> Dict[str, Any]:
        """
        Generate comprehensive data profile.
        
        Args:
            df: Input DataFrame
            sample_size: Max rows to analyze for large datasets
            
        Returns:
            Profile dictionary
        """
        # Sample if too large
        if len(df) > sample_size:
            df_sample = df.sample(n=sample_size, random_state=42)
            logger.info(f"Sampling {sample_size} rows for profiling")
        else:
            df_sample = df
        
        profile = {
            "overview": self._get_overview(df),
            "columns": self._get_column_profiles(df_sample),
            "missing_values": self._get_missing_values(df),
            "duplicates": self._get_duplicates_info(df),
            "correlations": self._get_correlations(df_sample),
            "data_quality": self._get_data_quality_score(df),
            "recommendations": self._get_recommendations(df),
        }
        
        return profile
    
    def _get_overview(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get dataset overview."""
        return {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "total_cells": len(df) * len(df.columns),
            "memory_usage_bytes": df.memory_usage(deep=True).sum(),
            "memory_usage_mb": df.memory_usage(deep=True).sum() / (1024 * 1024),
            "column_types": df.dtypes.astype(str).to_dict(),
            "numeric_columns": len(df.select_dtypes(include=[np.number]).columns),
            "categorical_columns": len(df.select_dtypes(include=['object', 'category']).columns),
            "datetime_columns": len(df.select_dtypes(include=['datetime64']).columns),
        }
    
    def _get_column_profiles(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get detailed profile for each column."""
        profiles = {}
        
        for col in df.columns:
            col_profile = {
                "dtype": str(df[col].dtype),
                "non_null_count": int(df[col].notna().sum()),
                "null_count": int(df[col].isna().sum()),
                "null_percentage": float(df[col].isna().mean() * 100),
                "unique_count": int(df[col].nunique()),
                "unique_percentage": float(df[col].nunique() / len(df) * 100),
            }
            
            # Numeric stats
            if df[col].dtype in [np.float64, np.int64, float, int]:
                col_profile["type"] = "numeric"
                col_profile["stats"] = {
                    "mean": float(df[col].mean()) if not df[col].isna().all() else None,
                    "std": float(df[col].std()) if not df[col].isna().all() else None,
                    "min": float(df[col].min()) if not df[col].isna().all() else None,
                    "max": float(df[col].max()) if not df[col].isna().all() else None,
                    "median": float(df[col].median()) if not df[col].isna().all() else None,
                    "q1": float(df[col].quantile(0.25)) if not df[col].isna().all() else None,
                    "q3": float(df[col].quantile(0.75)) if not df[col].isna().all() else None,
                    "skewness": float(df[col].skew()) if not df[col].isna().all() else None,
                    "kurtosis": float(df[col].kurtosis()) if not df[col].isna().all() else None,
                }
                
            # Categorical stats
            elif df[col].dtype in ['object', 'category']:
                col_profile["type"] = "categorical"
                value_counts = df[col].value_counts().head(10)
                col_profile["top_values"] = value_counts.to_dict()
                col_profile["most_frequent"] = value_counts.index[0] if len(value_counts) > 0 else None
                
                # Check for PII
                pii_info = self.pii_filter.detect_pii_columns(df[[col]])
                col_profile["is_pii"] = col in pii_info
                col_profile["pii_type"] = pii_info.get(col)
            
            # Boolean stats
            if df[col].dtype == bool or df[col].nunique() == 2:
                col_profile["type"] = "boolean"
                if df[col].dtype == bool:
                    col_profile["true_count"] = int(df[col].sum())
                    col_profile["false_count"] = int(len(df) - df[col].sum())
            
            profiles[col] = col_profile
        
        return profiles
    
    def _get_missing_values(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get missing values analysis."""
        null_counts = df.isnull().sum()
        null_percentages = (df.isnull().mean() * 100).round(2)
        
        # Columns with nulls
        cols_with_nulls = null_counts[null_counts > 0].sort_values(ascending=False)
        
        # Missing value patterns
        missing_patterns = {}
        for col in cols_with_nulls.index:
            if null_percentages[col] > 50:
                missing_patterns[col] = "high_missing (>50%)"
            elif null_percentages[col] > 20:
                missing_patterns[col] = "moderate_missing (20-50%)"
            elif null_percentages[col] > 5:
                missing_patterns[col] = "low_missing (5-20%)"
            else:
                missing_patterns[col] = "minimal_missing (<5%)"
        
        return {
            "total_nulls": int(null_counts.sum()),
            "null_percentage": float(df.isnull().mean().mean() * 100),
            "columns_with_nulls": len(cols_with_nulls),
            "columns_complete": len(df.columns) - len(cols_with_nulls),
            "null_by_column": null_counts.to_dict(),
            "null_percentage_by_column": null_percentages.to_dict(),
            "missing_patterns": missing_patterns,
        }
    
    def _get_duplicates_info(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get duplicates analysis."""
        duplicate_rows = df.duplicated().sum()
        
        # Per-column duplicates
        column_duplicates = {}
        for col in df.columns:
            col_dups = df[col].duplicated().sum()
            if col_dups > 0:
                column_duplicates[col] = {
                    "duplicate_count": int(col_dups),
                    "duplicate_percentage": float(col_dups / len(df) * 100),
                }
        
        return {
            "duplicate_rows": int(duplicate_rows),
            "duplicate_percentage": float(duplicate_rows / len(df) * 100),
            "unique_rows": int(len(df) - duplicate_rows),
            "column_duplicates": column_duplicates,
        }
    
    def _get_correlations(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get correlation analysis for numeric columns."""
        numeric_df = df.select_dtypes(include=[np.number])
        
        if len(numeric_df.columns) < 2:
            return {"note": "Not enough numeric columns for correlation analysis"}
        
        corr_matrix = numeric_df.corr()
        
        # Find highly correlated pairs
        high_correlations = []
        columns = corr_matrix.columns
        for i in range(len(columns)):
            for j in range(i + 1, len(columns)):
                corr_value = corr_matrix.iloc[i, j]
                if abs(corr_value) > 0.7:  # Threshold for high correlation
                    high_correlations.append({
                        "column1": columns[i],
                        "column2": columns[j],
                        "correlation": float(corr_value),
                        "strength": "strong" if abs(corr_value) > 0.8 else "moderate",
                    })
        
        # Sort by absolute correlation
        high_correlations.sort(key=lambda x: abs(x["correlation"]), reverse=True)
        
        return {
            "correlation_matrix": corr_matrix.to_dict(),
            "high_correlations": high_correlations[:20],  # Top 20
            "highly_correlated_pairs": len(high_correlations),
        }
    
    def _get_data_quality_score(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate overall data quality score."""
        scores = {}
        
        # Completeness score (based on null percentage)
        completeness = (1 - df.isnull().mean().mean()) * 100
        scores["completeness"] = round(completeness, 2)
        
        # Uniqueness score (based on duplicate rows)
        uniqueness = (1 - df.duplicated().mean()) * 100
        scores["uniqueness"] = round(uniqueness, 2)
        
        # Consistency score (based on data types)
        type_consistency = 100.0  # Assume consistent unless proven otherwise
        for col in df.columns:
            if df[col].dtype == 'object':
                # Check for mixed types in string column
                non_null = df[col].dropna()
                if len(non_null) > 0:
                    numeric_in_string = pd.to_numeric(non_null, errors='coerce').notna().sum()
                    if numeric_in_string > 0 and numeric_in_string < len(non_null):
                        type_consistency -= 10
        scores["consistency"] = max(0, type_consistency)
        
        # Overall score (weighted average)
        overall = (scores["completeness"] * 0.4 + 
                   scores["uniqueness"] * 0.3 + 
                   scores["consistency"] * 0.3)
        
        return {
            "overall_score": round(overall, 2),
            "scores": scores,
            "grade": self._get_grade(overall),
        }
    
    def _get_grade(self, score: float) -> str:
        """Get letter grade from score."""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"
    
    def _get_recommendations(self, df: pd.DataFrame) -> List[str]:
        """Generate data quality recommendations."""
        recommendations = []
        
        # Null recommendations
        null_percentages = df.isnull().mean() * 100
        for col, pct in null_percentages.items():
            if pct > 50:
                recommendations.append(f"Consider dropping column '{col}' (>50% null values)")
            elif pct > 20:
                recommendations.append(f"Consider imputation for column '{col}' ({pct:.1f}% null)")
        
        # Duplicate recommendations
        dup_pct = df.duplicated().mean() * 100
        if dup_pct > 10:
            recommendations.append(f"Remove {int(df.duplicated().sum())} duplicate rows ({dup_pct:.1f}%)")
        
        # Type recommendations
        for col in df.columns:
            if df[col].dtype == 'object':
                # Check if could be numeric
                numeric_ratio = pd.to_numeric(df[col], errors='coerce').notna().mean()
                if numeric_ratio > 0.9:
                    recommendations.append(f"Consider converting '{col}' to numeric type")
        
        # PII recommendations
        pii_columns = self.pii_filter.detect_pii_columns(df)
        if pii_columns:
            recommendations.append(f"Anonymize {len(pii_columns)} PII columns before sharing")
        
        # Correlation recommendations
        numeric_df = df.select_dtypes(include=[np.number])
        if len(numeric_df.columns) > 1:
            corr_matrix = numeric_df.corr()
            for i in range(len(corr_matrix.columns)):
                for j in range(i + 1, len(corr_matrix.columns)):
                    if abs(corr_matrix.iloc[i, j]) > 0.95:
                        recommendations.append(
                            f"Columns '{corr_matrix.columns[i]}' and '{corr_matrix.columns[j]}' "
                            f"are highly correlated (r={corr_matrix.iloc[i, j]:.2f})"
                        )
        
        if not recommendations:
            recommendations.append("Data quality looks good! No major issues detected.")
        
        return recommendations
    
    def get_summary_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get quick summary statistics."""
        return {
            "shape": df.shape,
            "rows": len(df),
            "columns": len(df.columns),
            "memory_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2),
            "null_count": int(df.isnull().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "numeric_columns": list(df.select_dtypes(include=[np.number]).columns),
            "categorical_columns": list(df.select_dtypes(include=['object', 'category']).columns),
        }


# Global profiler instance
data_profiler = DataProfiler()
