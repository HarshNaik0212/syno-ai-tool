"""
Operation Executor - Executes data operations with rollback support
"""
from typing import Dict, Any, Optional, Tuple
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils import logger, generate_file_id
from app.utils.exceptions import DataCleaningException, DataFormatException, SyntheticDataException
from app.models import Dataset
from datetime import datetime


class OperationExecutor:
    """Execute data operations with rollback capability."""
    
    def __init__(self):
        self.operation_handlers = {
            "clean_data": self._execute_clean,
            "format_data": self._execute_format,
            "generate_synthetic": self._execute_generate,
            "augment_data": self._execute_augment,
            "merge_data": self._execute_merge,
            "anonymize": self._execute_anonymize,
            "create_row": self._execute_create_row,
            "update_row": self._execute_update_row,
            "delete_row": self._execute_delete_row,
            "drop_column": self._execute_drop_column,
            "add_column": self._execute_add_column,
            "show_stats": self._execute_show_stats,
            "slice_data": self._execute_slice_data,
            "filter_data": self._execute_filter_data,
            "sort_data": self._execute_sort_data,
            "group_data": self._execute_group_data,
            "validate_data": self._execute_validate_data,
        }
    
    async def execute(
        self,
        db: AsyncSession,
        session_id: str,
        intent: str,
        df: pd.DataFrame,
        parameters: Dict[str, Any],
        dataset_id: str,
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Execute an operation on the DataFrame.
        
        Returns:
            Tuple of (result_dataframe, result_summary)
        """
        logger.info(f"Executing operation: {intent} with params: {parameters}")
        
        handler = self.operation_handlers.get(intent)
        
        if handler:
            try:
                result_df, summary = await handler(df, parameters)
                logger.info(f"Operation {intent} completed: {summary}")
                return result_df, summary
            except Exception as e:
                logger.error(f"Operation {intent} failed: {e}")
                raise
        else:
            raise ValueError(f"Unknown operation: {intent}")
    
    async def _execute_clean(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute cleaning operations."""
        from app.cleaning import DataCleaner
        
        cleaner = DataCleaner()
        operations = params.get("operations", ["remove_nulls", "remove_duplicates"])
        
        result_df = df.copy()
        summary = {"operations_performed": [], "before_shape": df.shape}
        
        for op in operations:
            if op == "remove_nulls":
                strategy = params.get("null_strategy", "drop")
                result_df = cleaner.remove_nulls(result_df, strategy=strategy)
                summary["operations_performed"].append("remove_nulls")
            
            elif op == "remove_duplicates":
                result_df = cleaner.remove_duplicates(result_df)
                summary["operations_performed"].append("remove_duplicates")
            
            elif op == "remove_outliers":
                method = params.get("outlier_method", "iqr")
                columns = params.get("columns")
                result_df = cleaner.remove_outliers(result_df, method=method, columns=columns)
                summary["operations_performed"].append("remove_outliers")
        
        summary["after_shape"] = result_df.shape
        summary["rows_removed"] = df.shape[0] - result_df.shape[0]
        
        return result_df, summary
    
    async def _execute_format(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute formatting operations."""
        from app.formatting import DataFormatter
        
        formatter = DataFormatter()
        operation = params.get("operation", "rename")
        
        result_df = df.copy()
        summary = {"operations_performed": []}
        
        if operation == "rename":
            from_col = params.get("from")
            to_col = params.get("to")
            if from_col and to_col:
                result_df = formatter.rename_column(result_df, from_col, to_col)
                summary["operations_performed"].append(f"rename {from_col} to {to_col}")
        
        elif operation == "reorder":
            columns = params.get("columns", [])
            if columns:
                result_df = formatter.reorder_columns(result_df, columns)
                summary["operations_performed"].append("reorder columns")
        
        elif operation == "change_type":
            column = params.get("column")
            dtype = params.get("dtype")
            if column and dtype:
                result_df = formatter.change_type(result_df, column, dtype)
                summary["operations_performed"].append(f"change {column} to {dtype}")
        
        elif operation == "select_columns":
            columns = params.get("columns", [])
            if columns:
                result_df = formatter.select_columns(result_df, columns)
                summary["operations_performed"].append("select columns")
        
        summary["final_columns"] = list(result_df.columns)
        summary["final_shape"] = result_df.shape
        
        return result_df, summary
    
    async def _execute_generate(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute synthetic data generation."""
        from app.generation import SyntheticDataGenerator
        
        generator = SyntheticDataGenerator()
        num_rows = params.get("num_rows", 1000)
        model_type = params.get("model", "ctgan")
        match_column = params.get("match_column")
        
        logger.info(f"Generating {num_rows} synthetic rows using {model_type}")
        
        result_df, model_info = await generator.generate(
            df,
            num_rows=num_rows,
            model_type=model_type,
            match_column=match_column,
        )
        
        summary = {
            "generated_rows": num_rows,
            "model_type": model_type,
            "model_info": model_info,
            "final_shape": result_df.shape,
        }
        
        return result_df, summary
    
    async def _execute_augment(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute data augmentation."""
        from app.augmentation import DataAugmenter
        
        augmenter = DataAugmenter()
        operation = params.get("operation", "sample")
        
        result_df = df.copy()
        summary = {"operation": operation}
        
        if operation == "sample":
            num_rows = params.get("num_rows", 1000)
            method = params.get("method", "random")
            column = params.get("column")
            
            result_df = augmenter.sample(result_df, num_rows, method=method, column=column)
            summary["sample_size"] = num_rows
            summary["method"] = method
        
        elif operation == "smote":
            target_column = params.get("target_column")
            sampling_strategy = params.get("sampling_strategy", 1.0)
            
            if target_column:
                result_df = augmenter.smote(
                    result_df,
                    target_column=target_column,
                    sampling_strategy=sampling_strategy,
                )
                summary["target_column"] = target_column
                summary["sampling_strategy"] = sampling_strategy
        
        elif operation == "noise":
            columns = params.get("columns")
            noise_level = params.get("noise_level", 0.1)
            
            result_df = augmenter.add_noise(result_df, columns=columns, noise_level=noise_level)
            summary["noise_level"] = noise_level
        
        summary["final_shape"] = result_df.shape
        
        return result_df, summary
    
    async def _execute_merge(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute merge/concat operations."""
        # This requires access to another dataset - handled in API layer
        other_df = params.get("other_dataframe")
        how = params.get("how", "concat")
        on = params.get("on")
        
        if other_df is None:
            raise ValueError("Merge requires another dataframe")
        
        if how == "concat":
            result_df = pd.concat([df, other_df], ignore_index=True)
        elif how == "join":
            result_df = df.merge(other_df, on=on, how="inner")
        else:
            raise ValueError(f"Unknown merge type: {how}")
        
        summary = {
            "merge_type": how,
            "left_shape": df.shape,
            "right_shape": other_df.shape,
            "result_shape": result_df.shape,
        }
        
        return result_df, summary
    
    async def _execute_anonymize(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute anonymization."""
        from app.cleaning import PIIFilter
        
        pii_filter = PIIFilter()
        columns = params.get("columns")
        method = params.get("method", "mask")
        
        result_df = df.copy()
        
        if columns:
            for col in columns:
                if col in result_df.columns:
                    if method == "mask":
                        result_df[col] = "******"
                    elif method == "hash":
                        result_df[col] = result_df[col].apply(lambda x: hash(str(x)) % 1000000)
                    elif method == "redact":
                        result_df[col] = "[REDACTED]"
        else:
            # Auto-detect PII
            result_df, detected = pii_filter.anonymize(result_df, method=method)
            summary = {"detected_pii_columns": detected, "method": method}
            return result_df, summary
        
        summary = {"anonymized_columns": columns, "method": method}
        return result_df, summary

    async def _execute_create_row(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute row creation - add a new row to the dataset."""
        row_data = params.get("row_data", {})
        
        if not row_data:
            raise ValueError("Create row requires row_data with column values")
        
        result_df = df.copy()
        
        # Create new row with provided data, fill missing columns with None
        new_row = {}
        for col in result_df.columns:
            new_row[col] = row_data.get(col, None)
        
        # Add any extra columns not in current dataset
        for key in row_data.keys():
            if key not in result_df.columns:
                result_df[key] = None
                new_row[key] = row_data[key]
        
        result_df = pd.concat([result_df, pd.DataFrame([new_row])], ignore_index=True)
        
        summary = {
            "operation": "create_row",
            "rows_added": 1,
            "new_columns": [k for k in row_data.keys() if k not in df.columns],
        }
        
        return result_df, summary

    async def _execute_update_row(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute row update - modify existing rows based on conditions."""
        updates = params.get("updates", {})
        condition_column = params.get("condition_column")
        condition_value = params.get("condition_value")
        
        result_df = df.copy()
        rows_updated = 0
        
        if condition_column and condition_column in result_df.columns:
            # Update rows matching condition
            mask = result_df[condition_column] == condition_value
            rows_updated = mask.sum()
            
            for col, value in updates.items():
                if col in result_df.columns:
                    result_df.loc[mask, col] = value
        else:
            # Update specific row by index
            row_index = params.get("row_index", 0)
            if 0 <= row_index < len(result_df):
                for col, value in updates.items():
                    if col in result_df.columns:
                        result_df.at[row_index, col] = value
                rows_updated = 1
        
        summary = {
            "operation": "update_row",
            "rows_updated": int(rows_updated),
            "columns_modified": list(updates.keys()),
        }
        
        return result_df, summary

    async def _execute_delete_row(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute row deletion - remove rows based on conditions or index."""
        result_df = df.copy()
        rows_deleted = 0
        
        condition_column = params.get("condition_column")
        condition_value = params.get("condition_value")
        row_index = params.get("row_index")
        
        if condition_column and condition_column in result_df.columns:
            # Delete rows matching condition
            before_count = len(result_df)
            result_df = result_df[result_df[condition_column] != condition_value]
            rows_deleted = before_count - len(result_df)
        elif row_index is not None:
            # Delete specific row by index
            if 0 <= row_index < len(result_df):
                result_df = result_df.drop(row_index).reset_index(drop=True)
                rows_deleted = 1
            else:
                raise ValueError(f"Row index {row_index} out of range")
        else:
            raise ValueError("Delete row requires either condition_column/condition_value or row_index")
        
        summary = {
            "operation": "delete_row",
            "rows_deleted": int(rows_deleted),
        }
        
        return result_df, summary

    async def _execute_drop_column(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute column deletion."""
        columns = params.get("columns", [])
        
        if not columns:
            raise ValueError("Drop column requires column name(s)")
        
        result_df = df.copy()
        dropped_columns = []
        
        for col in columns:
            if col in result_df.columns:
                result_df = result_df.drop(columns=[col])
                dropped_columns.append(col)
        
        summary = {
            "operation": "drop_column",
            "columns_dropped": dropped_columns,
        }
        
        return result_df, summary

    async def _execute_add_column(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute column addition with computed or constant values."""
        column_name = params.get("column_name")
        value = params.get("value")
        formula = params.get("formula")
        
        if not column_name:
            raise ValueError("Add column requires a column name")
        
        result_df = df.copy()
        
        if formula:
            # Compute column from formula (simple arithmetic on existing columns)
            try:
                # Parse formula like "col1 + col2" or "col1 * 2"
                import re
                # Replace column names with DataFrame references
                formula_parsed = formula
                for col in result_df.columns:
                    if col in formula_parsed:
                        formula_parsed = formula_parsed.replace(col, f"result_df['{col}']")
                result_df[column_name] = eval(formula_parsed)
            except Exception as e:
                raise ValueError(f"Invalid formula: {formula}. Error: {str(e)}")
        elif value is not None:
            # Fill with constant value
            result_df[column_name] = value
        else:
            # Fill with None/NaN
            result_df[column_name] = None
        
        summary = {
            "operation": "add_column",
            "column_name": column_name,
            "value_type": type(value).__name__ if value is not None else "formula" if formula else "null",
        }
        
        return result_df, summary

    async def _execute_show_stats(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute statistics generation - returns DataFrame unchanged with stats in summary."""
        from app.profiling import DataProfiler
        
        profiler = DataProfiler()
        profile = profiler.profile(df)
        
        # Generate chart data suggestions
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        summary = {
            "operation": "show_stats",
            "profile": profile,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "numeric_columns": numeric_cols,
            "categorical_columns": categorical_cols,
            "memory_usage": df.memory_usage(deep=True).sum(),
            "suggested_charts": {
                "numeric": [
                    {"column": col, "type": "histogram", "description": f"Distribution of {col}"}
                    for col in numeric_cols[:5]
                ],
                "categorical": [
                    {"column": col, "type": "bar", "description": f"Count of {col}"}
                    for col in categorical_cols[:5]
                ],
                "correlation": {
                    "type": "heatmap",
                    "description": "Correlation matrix of numeric columns",
                    "enabled": len(numeric_cols) >= 2
                }
            }
        }
        
        return df, summary

    async def _execute_slice_data(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute data slicing - drop first/last N rows, or get specific range."""
        result_df = df.copy()
        action = params.get("action", "drop_first")
        count = params.get("count", 100)
        
        if action == "drop_first":
            result_df = result_df.iloc[count:].reset_index(drop=True)
            rows_removed = count
        elif action == "drop_last":
            result_df = result_df.iloc[:-count].reset_index(drop=True)
            rows_removed = count
        elif action == "first_n":
            result_df = result_df.head(count).reset_index(drop=True)
            rows_removed = len(df) - len(result_df)
        elif action == "last_n":
            result_df = result_df.tail(count).reset_index(drop=True)
            rows_removed = len(df) - len(result_df)
        elif action == "range":
            start = params.get("start", 0)
            end = params.get("end", count)
            result_df = result_df.iloc[start:end].reset_index(drop=True)
            rows_removed = len(df) - len(result_df)
        else:
            raise ValueError(f"Unknown slice action: {action}")
        
        summary = {
            "operation": "slice_data",
            "action": action,
            "rows_removed": int(rows_removed),
            "rows_remaining": len(result_df),
        }
        
        return result_df, summary

    async def _execute_filter_data(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute data filtering based on conditions."""
        result_df = df.copy()
        column = params.get("column")
        operator = params.get("operator", "==")
        value = params.get("value")
        
        if not column or column not in result_df.columns:
            raise ValueError(f"Filter requires valid column name. Got: {column}")
        
        before_count = len(result_df)
        
        try:
            if operator == "==":
                result_df = result_df[result_df[column] == value]
            elif operator == "!=":
                result_df = result_df[result_df[column] != value]
            elif operator == ">":
                result_df = result_df[result_df[column] > value]
            elif operator == "<":
                result_df = result_df[result_df[column] < value]
            elif operator == ">=":
                result_df = result_df[result_df[column] >= value]
            elif operator == "<=":
                result_df = result_df[result_df[column] <= value]
            elif operator == "contains":
                result_df = result_df[result_df[column].astype(str).str.contains(str(value), na=False)]
            elif operator == "in":
                values = value if isinstance(value, list) else [value]
                result_df = result_df[result_df[column].isin(values)]
            elif operator == "notnull":
                result_df = result_df[result_df[column].notna()]
            elif operator == "isnull":
                result_df = result_df[result_df[column].isna()]
            else:
                raise ValueError(f"Unknown operator: {operator}")
        except Exception as e:
            raise ValueError(f"Filter failed: {str(e)}")
        
        summary = {
            "operation": "filter_data",
            "column": column,
            "operator": operator,
            "value": str(value),
            "rows_before": before_count,
            "rows_after": len(result_df),
            "rows_filtered": before_count - len(result_df),
        }
        
        return result_df, summary

    async def _execute_sort_data(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute data sorting."""
        column = params.get("column")
        ascending = params.get("ascending", True)
        
        if not column or column not in df.columns:
            raise ValueError(f"Sort requires valid column name. Got: {column}")
        
        result_df = df.sort_values(by=column, ascending=ascending).reset_index(drop=True)
        
        summary = {
            "operation": "sort_data",
            "column": column,
            "ascending": ascending,
            "rows_sorted": len(result_df),
        }
        
        return result_df, summary

    async def _execute_group_data(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute group by and aggregate operations."""
        group_column = params.get("group_column")
        agg_column = params.get("agg_column")
        agg_func = params.get("agg_func", "count")
        
        if not group_column or group_column not in df.columns:
            raise ValueError(f"Group by requires valid column name. Got: {group_column}")
        
        if agg_column and agg_column in df.columns:
            # Perform aggregation
            if agg_func == "count":
                result_df = df.groupby(group_column).size().reset_index(name='count')
            elif agg_func == "sum":
                result_df = df.groupby(group_column)[agg_column].sum().reset_index()
            elif agg_func == "mean":
                result_df = df.groupby(group_column)[agg_column].mean().reset_index()
            elif agg_func == "min":
                result_df = df.groupby(group_column)[agg_column].min().reset_index()
            elif agg_func == "max":
                result_df = df.groupby(group_column)[agg_column].max().reset_index()
            else:
                raise ValueError(f"Unknown aggregation function: {agg_func}")
        else:
            # Just count
            result_df = df.groupby(group_column).size().reset_index(name='count')
        
        summary = {
            "operation": "group_data",
            "group_column": group_column,
            "agg_column": agg_column,
            "agg_func": agg_func,
            "unique_groups": len(result_df),
        }
        
        return result_df, summary

    async def _execute_validate_data(self, df: pd.DataFrame, params: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute data validation and format checking."""
        # Check for nulls
        null_counts = df.isnull().sum()
        total_nulls = null_counts.sum()
        null_columns = null_counts[null_counts > 0].to_dict()
        
        # Check for duplicates
        duplicate_count = df.duplicated().sum()
        
        # Check data types
        dtypes = df.dtypes.to_dict()
        type_summary = {}
        for col, dtype in dtypes.items():
            type_summary[col] = {
                "type": str(dtype),
                "null_count": int(null_counts[col]),
                "unique_count": int(df[col].nunique()),
            }
        
        # Check for outliers (numeric columns only)
        numeric_cols = df.select_dtypes(include=['number']).columns
        outlier_info = {}
        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            outliers = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
            outlier_info[col] = {
                "min": float(df[col].min()),
                "max": float(df[col].max()),
                "mean": float(df[col].mean()),
                "std": float(df[col].std()),
                "outliers": int(outliers),
            }
        
        # Data quality score (0-100)
        null_penalty = (total_nulls / (len(df) * len(df.columns))) * 50 if len(df) > 0 else 0
        duplicate_penalty = (duplicate_count / len(df)) * 30 if len(df) > 0 else 0
        quality_score = max(0, 100 - null_penalty - duplicate_penalty)
        
        # Format validation
        format_issues = []
        for col in df.columns:
            if df[col].dtype == 'object':
                # Check if strings have inconsistent formatting
                has_leading_spaces = df[col].astype(str).str.startswith(' ').any()
                has_trailing_spaces = df[col].astype(str).str.endswith(' ').any()
                if has_leading_spaces or has_trailing_spaces:
                    format_issues.append(f"Column '{col}' has inconsistent whitespace")
        
        summary = {
            "operation": "validate_data",
            "quality_score": round(quality_score, 1),
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "total_nulls": int(total_nulls),
            "null_columns": null_columns,
            "duplicate_rows": int(duplicate_count),
            "column_types": type_summary,
            "numeric_stats": outlier_info,
            "format_issues": format_issues,
            "recommendations": [],
        }
        
        # Generate recommendations
        recommendations = []
        if total_nulls > 0:
            recommendations.append(f"Dataset has {total_nulls} null values across {len(null_columns)} columns. Consider removing or imputing them.")
        if duplicate_count > 0:
            recommendations.append(f"Found {duplicate_count} duplicate rows. Consider deduplicating.")
        if format_issues:
            recommendations.extend(format_issues)
        if quality_score >= 90:
            recommendations.append("Dataset quality is excellent! Ready for analysis or ML training.")
        elif quality_score >= 70:
            recommendations.append("Dataset quality is good. Minor cleanup recommended.")
        else:
            recommendations.append("Dataset needs cleaning before ML training. Run 'clean this dataset' to fix issues.")
        
        summary["recommendations"] = recommendations
        
        return df, summary


# Global operation executor instance
operation_executor = OperationExecutor()
