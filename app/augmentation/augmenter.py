"""
Data Augmentation Module
"""
import pandas as pd
import numpy as np
from typing import List, Optional, Dict, Any
from app.utils import logger
from app.utils.exceptions import DataFormatException


class DataAugmenter:
    """Augment datasets using various techniques."""
    
    def sample(
        self,
        df: pd.DataFrame,
        num_rows: int,
        method: str = "random",
        column: str = None,
        random_state: int = 42,
    ) -> pd.DataFrame:
        """
        Sample data from DataFrame.
        
        Args:
            df: Input DataFrame
            num_rows: Number of rows to sample
            method: 'random', 'stratified', 'head', 'tail'
            column: Column for stratified sampling
            random_state: Random seed
            
        Returns:
            Sampled DataFrame
        """
        logger.info(f"Sampling {num_rows} rows using {method}")
        
        if method == "random":
            return df.sample(n=num_rows, random_state=random_state, replace=len(df) < num_rows)
        
        elif method == "stratified":
            if column is None:
                raise DataFormatException("Stratified sampling requires a column parameter")
            if column not in df.columns:
                raise DataFormatException(f"Column '{column}' not found")
            
            # Stratified sampling
            return df.groupby(column, group_keys=False).apply(
                lambda x: x.sample(n=max(1, num_rows // len(df[column].unique())), random_state=random_state)
            ).sample(n=num_rows, random_state=random_state)
        
        elif method == "head":
            return df.head(num_rows)
        
        elif method == "tail":
            return df.tail(num_rows)
        
        else:
            raise DataFormatException(f"Unknown sampling method: {method}")
    
    def smote(
        self,
        df: pd.DataFrame,
        target_column: str,
        sampling_strategy: float = 1.0,
        random_state: int = 42,
    ) -> pd.DataFrame:
        """
        Apply SMOTE for oversampling minority classes.
        
        Args:
            df: Input DataFrame
            target_column: Target/class column for SMOTE
            sampling_strategy: Ratio of oversampling (1.0 = balanced)
            random_state: Random seed
            
        Returns:
            Augmented DataFrame
        """
        logger.info(f"Applying SMOTE on '{target_column}' with strategy {sampling_strategy}")
        
        try:
            from imblearn.over_sampling import SMOTE
            
            # Separate features and target
            X = df.drop(columns=[target_column])
            y = df[target_column]
            
            # Handle categorical features
            categorical_cols = X.select_dtypes(include=['object', 'category']).columns
            if len(categorical_cols) > 0:
                # Encode categorical columns for SMOTE
                X_encoded = X.copy()
                for col in categorical_cols:
                    X_encoded[col] = X_encoded[col].astype('category').cat.codes
            
            # Apply SMOTE
            smote = SMOTE(
                sampling_strategy=sampling_strategy,
                random_state=random_state,
                k_neighbors=min(5, len(df) - 1),
            )
            
            X_resampled, y_resampled = smote.fit_resample(X_encoded if len(categorical_cols) > 0 else X, y)
            
            # Reconstruct DataFrame
            result_df = pd.DataFrame(X_resampled, columns=X.columns)
            result_df[target_column] = y_resampled
            
            logger.info(f"SMOTE: {len(df)} -> {len(result_df)} rows")
            return result_df
            
        except ImportError:
            logger.warning("imbalanced-learn not available, using random oversampling")
            return self._random_oversample(df, target_column, sampling_strategy)
        except Exception as e:
            logger.error(f"SMOTE failed: {e}, using random oversampling")
            return self._random_oversample(df, target_column, sampling_strategy)
    
    def _random_oversample(
        self,
        df: pd.DataFrame,
        target_column: str,
        sampling_strategy: float,
    ) -> pd.DataFrame:
        """Fallback random oversampling."""
        # Find minority class
        class_counts = df[target_column].value_counts()
        min_class = class_counts.idxmin()
        min_count = class_counts.min()
        target_count = int(class_counts.max() * sampling_strategy)
        
        # Oversample minority class
        minority_df = df[df[target_column] == min_class]
        majority_df = df[df[target_column] != min_class]
        
        oversampled = minority_df.sample(n=target_count, replace=True, random_state=42)
        
        result_df = pd.concat([majority_df, oversampled], ignore_index=True)
        logger.info(f"Random oversample: {len(df)} -> {len(result_df)} rows")
        
        return result_df
    
    def add_noise(
        self,
        df: pd.DataFrame,
        columns: List[str] = None,
        noise_level: float = 0.1,
        noise_type: str = "gaussian",
        random_state: int = 42,
    ) -> pd.DataFrame:
        """
        Add noise to numeric columns.
        
        Args:
            df: Input DataFrame
            columns: Columns to add noise to (None = all numeric)
            noise_level: Standard deviation of noise as fraction of column std
            noise_type: 'gaussian', 'uniform', 'laplace'
            random_state: Random seed
            
        Returns:
            DataFrame with noise added
        """
        result_df = df.copy().astype(float)
        
        if columns is None:
            columns = result_df.select_dtypes(include=[np.number]).columns.tolist()
        
        np.random.seed(random_state)
        
        for col in columns:
            if col not in result_df.columns:
                continue
            
            col_std = result_df[col].std()
            if col_std == 0:
                continue
            
            noise_std = col_std * noise_level
            
            if noise_type == "gaussian":
                noise = np.random.normal(0, noise_std, len(result_df))
            elif noise_type == "uniform":
                noise = np.random.uniform(-noise_std, noise_std, len(result_df))
            elif noise_type == "laplace":
                noise = np.random.laplace(0, noise_std, len(result_df))
            else:
                raise DataFormatException(f"Unknown noise type: {noise_type}")
            
            result_df[col] = result_df[col] + noise
        
        logger.info(f"Added {noise_type} noise to {len(columns)} columns (level={noise_level})")
        return result_df
    
    def augment_with_synthetic(
        self,
        df: pd.DataFrame,
        num_synthetic: int,
        method: str = "smote",
        target_column: str = None,
    ) -> pd.DataFrame:
        """
        Augment data by adding synthetic samples.
        
        Args:
            df: Input DataFrame
            num_synthetic: Number of synthetic rows to add
            method: 'smote', 'noise', 'interpolation'
            target_column: Target column for SMOTE
            
        Returns:
            Augmented DataFrame
        """
        if method == "smote" and target_column:
            # Use SMOTE to generate synthetic samples
            current_len = len(df)
            target_count = current_len + num_synthetic
            
            # Calculate sampling strategy to achieve target
            class_counts = df[target_column].value_counts()
            min_class_count = class_counts.min()
            max_class_count = class_counts.max()
            
            # Approximate sampling strategy
            sampling_strategy = min(5.0, target_count / max_class_count)
            
            augmented = self.smote(df, target_column, sampling_strategy=sampling_strategy)
            
            # Sample to exact size
            if len(augmented) > target_count:
                augmented = augmented.sample(n=target_count, random_state=42)
            
            return augmented
        
        elif method == "noise":
            # Generate noisy copies
            noisy_copies = []
            rows_per_copy = max(1, num_synthetic // 5)
            
            for i in range(5):
                noise_level = 0.05 + (i * 0.05)  # Varying noise levels
                noisy = self.add_noise(df, noise_level=noise_level)
                noisy_copies.append(noisy.sample(n=rows_per_copy, random_state=42))
            
            synthetic = pd.concat(noisy_copies, ignore_index=True)
            return pd.concat([df, synthetic], ignore_index=True)
        
        elif method == "interpolation":
            # Generate interpolated samples
            synthetic_rows = []
            
            for _ in range(num_synthetic):
                # Pick two random rows and interpolate
                idx1, idx2 = np.random.choice(len(df), 2, replace=False)
                row1 = df.iloc[idx1]
                row2 = df.iloc[idx2]
                
                # Interpolate numeric columns
                alpha = np.random.random()
                new_row = row1.copy()
                
                for col in df.select_dtypes(include=[np.number]).columns:
                    new_row[col] = alpha * row1[col] + (1 - alpha) * row2[col]
                
                synthetic_rows.append(new_row)
            
            synthetic_df = pd.DataFrame(synthetic_rows)
            return pd.concat([df, synthetic_df], ignore_index=True)
        
        else:
            raise DataFormatException(f"Unknown augmentation method: {method}")
    
    def bootstrap(
        self,
        df: pd.DataFrame,
        n_iterations: int = 100,
        sample_size: int = None,
    ) -> List[pd.DataFrame]:
        """
        Generate bootstrap samples.
        
        Args:
            df: Input DataFrame
            n_iterations: Number of bootstrap samples
            sample_size: Size of each sample (default = len(df))
            
        Returns:
            List of bootstrap DataFrames
        """
        if sample_size is None:
            sample_size = len(df)
        
        samples = []
        for i in range(n_iterations):
            sample = df.sample(n=sample_size, replace=True, random_state=i)
            samples.append(sample)
        
        logger.info(f"Generated {n_iterations} bootstrap samples")
        return samples


# Global augmenter instance
data_augmenter = DataAugmenter()
