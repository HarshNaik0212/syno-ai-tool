"""
Synthetic Data Generation Module using GAN/VAE models
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
import uuid
from app.utils import logger
from app.utils.exceptions import SyntheticDataException


class SyntheticDataGenerator:
    """Generate synthetic data using various models."""
    
    def __init__(self):
        self.models = {}
        self.model_paths = {}
    
    async def generate(
        self,
        df: pd.DataFrame,
        num_rows: int = 1000,
        model_type: str = "ctgan",
        match_column: str = None,
        epochs: int = None,  # Auto-determine if not specified
        verbose: bool = False,
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Generate synthetic data.

        Args:
            df: Training DataFrame
            num_rows: Number of rows to generate
            model_type: 'ctgan', 'tvae', 'gaussian', or 'uniform'
            match_column: If specified, match distribution of this column
            epochs: Training epochs (auto-calculated if None)
            verbose: Show training progress

        Returns:
            Tuple of (synthetic DataFrame, model info)
        """
        logger.info(f"Generating {num_rows} synthetic rows using {model_type}")

        if len(df) < 10:
            raise SyntheticDataException("Need at least 10 rows for training")

        # Auto-calculate epochs based on dataset size
        if epochs is None:
            row_count = len(df)
            if row_count < 1000:
                epochs = 50
            elif row_count < 10000:
                epochs = 30
            elif row_count < 50000:
                epochs = 10
            else:
                epochs = 5  # Large datasets: minimal epochs for speed
            logger.info(f"Auto-set epochs to {epochs} for dataset size {row_count}")

        if model_type == "ctgan":
            return await self._generate_ctgan(df, num_rows, epochs, verbose)
        elif model_type == "tvae":
            return await self._generate_tvae(df, num_rows, epochs, verbose)
        elif model_type == "gaussian":
            return self._generate_gaussian(df, num_rows)
        elif model_type == "uniform":
            return self._generate_uniform(df, num_rows)
        elif model_type == "copula":
            return self._generate_copula(df, num_rows)
        else:
            raise SyntheticDataException(f"Unknown model type: {model_type}")
    
    async def _generate_ctgan(
        self,
        df: pd.DataFrame,
        num_rows: int,
        epochs: int,
        verbose: bool,
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Generate using CTGAN."""
        try:
            from sdv.single_table import CTGANSynthesizer
            from sdv.metadata import SingleTableMetadata

            # Identify categorical columns
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

            # Create metadata from DataFrame
            metadata = SingleTableMetadata()
            metadata.detect_from_dataframe(df)

            synthesizer = CTGANSynthesizer(
                metadata=metadata,
                epochs=epochs,
                verbose=verbose,
            )

            # Fit the model
            synthesizer.fit(df)

            # Generate synthetic data
            synthetic_df = synthesizer.sample(num_rows=num_rows)

            model_info = {
                "model_type": "CTGAN",
                "epochs": epochs,
                "training_rows": len(df),
                "categorical_columns": categorical_cols,
            }

            logger.info(f"CTGAN generated {len(synthetic_df)} rows")
            return synthetic_df, model_info

        except ImportError:
            logger.warning("SDV not available, falling back to Gaussian")
            return self._generate_gaussian(df, num_rows)
        except Exception as e:
            logger.error(f"CTGAN generation failed: {e}")
            return self._generate_gaussian(df, num_rows)

    async def _generate_tvae(
        self,
        df: pd.DataFrame,
        num_rows: int,
        epochs: int,
        verbose: bool,
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Generate using TVAE."""
        try:
            from sdv.single_table import TVAESynthesizer
            from sdv.metadata import SingleTableMetadata

            # Create metadata from DataFrame
            metadata = SingleTableMetadata()
            metadata.detect_from_dataframe(df)

            synthesizer = TVAESynthesizer(
                metadata=metadata,
                epochs=epochs,
                verbose=verbose,
            )

            synthesizer.fit(df)
            synthetic_df = synthesizer.sample(num_rows=num_rows)

            model_info = {
                "model_type": "TVAE",
                "epochs": epochs,
                "training_rows": len(df),
            }

            logger.info(f"TVAE generated {len(synthetic_df)} rows")
            return synthetic_df, model_info

        except ImportError:
            logger.warning("SDV not available, falling back to Gaussian")
            return self._generate_gaussian(df, num_rows)
        except Exception as e:
            logger.error(f"TVAE generation failed: {e}")
            return self._generate_gaussian(df, num_rows)
    
    def _generate_gaussian(
        self,
        df: pd.DataFrame,
        num_rows: int,
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Generate using Gaussian distribution (fallback)."""
        synthetic_data = {}
        
        for col in df.columns:
            if df[col].dtype in [np.float64, np.int64, float, int]:
                mean = df[col].mean()
                std = df[col].std()
                if std > 0:
                    synthetic_data[col] = np.random.normal(mean, std, num_rows)
                else:
                    synthetic_data[col] = np.full(num_rows, mean)
            else:
                # Categorical: sample from unique values
                unique_vals = df[col].dropna().unique()
                synthetic_data[col] = np.random.choice(unique_vals, num_rows)
        
        synthetic_df = pd.DataFrame(synthetic_data)
        
        model_info = {
            "model_type": "Gaussian",
            "training_rows": len(df),
            "note": "Simple Gaussian fallback",
        }
        
        logger.info(f"Gaussian generated {len(synthetic_df)} rows")
        return synthetic_df, model_info
    
    def _generate_uniform(
        self,
        df: pd.DataFrame,
        num_rows: int,
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Generate using uniform distribution."""
        synthetic_data = {}
        
        for col in df.columns:
            if df[col].dtype in [np.float64, np.int64, float, int]:
                min_val = df[col].min()
                max_val = df[col].max()
                synthetic_data[col] = np.random.uniform(min_val, max_val, num_rows)
            else:
                unique_vals = df[col].dropna().unique()
                synthetic_data[col] = np.random.choice(unique_vals, num_rows)
        
        synthetic_df = pd.DataFrame(synthetic_data)
        
        model_info = {
            "model_type": "Uniform",
            "training_rows": len(df),
        }
        
        return synthetic_df, model_info
    
    def _generate_copula(
        self,
        df: pd.DataFrame,
        num_rows: int,
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Generate using Copula distribution."""
        try:
            from sdv.single_table import GaussianCopulaSynthesizer
            
            synthesizer = GaussianCopulaSynthesizer()
            synthesizer.fit(df)
            synthetic_df = synthesizer.sample(num_rows)
            
            model_info = {
                "model_type": "Copula",
                "training_rows": len(df),
            }
            
            return synthetic_df, model_info
            
        except Exception as e:
            logger.warning(f"Copula generation failed: {e}, using Gaussian")
            return self._generate_gaussian(df, num_rows)
    
    async def generate_conditional(
        self,
        df: pd.DataFrame,
        conditions: Dict[str, Any],
        num_rows: int = 100,
        model_type: str = "ctgan",
    ) -> pd.DataFrame:
        """
        Generate synthetic data with conditions.
        
        Args:
            df: Training DataFrame
            conditions: Column-value pairs to condition on
            num_rows: Number of rows to generate
            model_type: Model to use
            
        Returns:
            Conditional synthetic DataFrame
        """
        logger.info(f"Generating {num_rows} rows with conditions: {conditions}")
        
        try:
            from sdv.single_table import CTGANSynthesizer
            
            synthesizer = CTGANSynthesizer(epochs=100)
            synthesizer.fit(df)
            
            # Use condition object
            from sdv.sampling import Condition
            condition = Condition(column_values=conditions, num_rows=num_rows)
            
            synthetic_df = synthesizer.sample_from_conditions([condition])
            
            return synthetic_df
            
        except Exception as e:
            logger.error(f"Conditional generation failed: {e}")
            # Fallback: filter and sample
            result = df.copy()
            for col, val in conditions.items():
                if col in result.columns:
                    result = result[result[col] == val]
            return result.sample(min(num_rows, len(result)), replace=len(result) < num_rows)
    
    def save_model(self, model_info: Dict[str, Any], path: str):
        """Save model metadata (actual models saved by SDV)."""
        model_id = str(uuid.uuid4())
        self.models[model_id] = model_info
        logger.info(f"Saved model metadata: {model_id}")
        return model_id
    
    def get_model_info(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Get model info by ID."""
        return self.models.get(model_id)


# Global generator instance
synthetic_generator = SyntheticDataGenerator()
