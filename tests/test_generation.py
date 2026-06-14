"""
Comprehensive Tests for Synthetic Data Generation Module
"""
import pytest
import pandas as pd
import numpy as np
from app.generation import SyntheticDataGenerator
from app.utils.exceptions import SyntheticDataException


class TestSyntheticDataGeneratorGenerate:
    """Test main generate method."""

    @pytest.fixture
    def small_df(self):
        """Create small DataFrame for testing."""
        return pd.DataFrame({
            'a': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            'b': [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
            'category': ['A', 'B', 'A', 'B', 'A', 'B', 'A', 'B', 'A', 'B']
        })

    def test_generate_gaussian(self, small_df):
        """Test Gaussian generation."""
        generator = SyntheticDataGenerator()
        result_df, model_info = generator._generate_gaussian(small_df, num_rows=20)
        
        assert len(result_df) == 20
        assert list(result_df.columns) == list(small_df.columns)
        assert model_info['model_type'] == 'Gaussian'

    def test_generate_uniform(self, small_df):
        """Test Uniform generation."""
        generator = SyntheticDataGenerator()
        result_df, model_info = generator._generate_uniform(small_df, num_rows=15)
        
        assert len(result_df) == 15
        assert model_info['model_type'] == 'Uniform'

    def test_generate_too_few_rows(self):
        """Test generation with too few rows raises error."""
        generator = SyntheticDataGenerator()
        tiny_df = pd.DataFrame({'a': [1, 2]})
        
        with pytest.raises(SyntheticDataException):
            import asyncio
            asyncio.get_event_loop().run_until_complete(
                generator.generate(tiny_df, num_rows=10)
            )

    def test_generate_unknown_model(self, small_df):
        """Test unknown model type raises error."""
        generator = SyntheticDataGenerator()
        
        with pytest.raises(SyntheticDataException):
            import asyncio
            asyncio.get_event_loop().run_until_complete(
                generator.generate(small_df, num_rows=20, model_type='unknown')
            )


class TestSyntheticDataGeneratorGaussian:
    """Test Gaussian generation specifics."""

    def test_gaussian_preserves_columns(self):
        """Test that Gaussian preserves column structure."""
        generator = SyntheticDataGenerator()
        df = pd.DataFrame({
            'numeric1': [1.0, 2.0, 3.0],
            'numeric2': [10, 20, 30],
            'category': ['A', 'B', 'A']
        })
        
        result_df, _ = generator._generate_gaussian(df, num_rows=100)
        
        assert set(result_df.columns) == set(df.columns)

    def test_gaussian_numeric_distribution(self):
        """Test Gaussian numeric column distribution."""
        generator = SyntheticDataGenerator()
        df = pd.DataFrame({'a': [10, 20, 30, 40, 50]})
        
        result_df, _ = generator._generate_gaussian(df, num_rows=1000)
        
        # Mean should be close to 30
        assert abs(result_df['a'].mean() - 30) < 5
        # Std should be reasonable
        assert result_df['a'].std() > 0

    def test_gaussian_categorical_sampling(self):
        """Test Gaussian categorical column sampling."""
        generator = SyntheticDataGenerator()
        df = pd.DataFrame({
            'category': ['A', 'B', 'A', 'B', 'A']
        })
        
        result_df, _ = generator._generate_gaussian(df, num_rows=100)
        
        # Should only contain original categories
        assert set(result_df['category'].unique()).issubset({'A', 'B'})


class TestSyntheticDataGeneratorUniform:
    """Test Uniform generation specifics."""

    def test_uniform_range_preservation(self):
        """Test that uniform generation preserves value ranges."""
        generator = SyntheticDataGenerator()
        df = pd.DataFrame({'a': [10, 20, 30, 40, 50]})
        
        result_df, _ = generator._generate_uniform(df, num_rows=1000)
        
        # Values should be within original range (approximately)
        assert result_df['a'].min() >= 9  # Small tolerance
        assert result_df['a'].max() <= 51


class TestSyntheticDataGeneratorCopula:
    """Test Copula generation."""

    def test_copula_fallback(self):
        """Test copula falls back to Gaussian on failure."""
        generator = SyntheticDataGenerator()
        df = pd.DataFrame({
            'a': [1, 2, 3, 4, 5],
            'b': [10, 20, 30, 40, 50]
        })
        
        result_df, model_info = generator._generate_copula(df, num_rows=20)
        
        assert len(result_df) == 20
        # Should either succeed or fallback to Gaussian
        assert model_info['model_type'] in ['Copula', 'Gaussian']


class TestSyntheticDataGeneratorConditional:
    """Test conditional generation."""

    def test_conditional_generation_fallback(self):
        """Test conditional generation with fallback."""
        generator = SyntheticDataGenerator()
        df = pd.DataFrame({
            'a': [1, 2, 3, 4, 5],
            'category': ['A', 'B', 'A', 'B', 'A']
        })
        
        import asyncio
        result_df = asyncio.get_event_loop().run_until_complete(
            generator.generate_conditional(
                df,
                conditions={'category': 'A'},
                num_rows=10
            )
        )
        
        # Should return filtered/sampled data
        assert len(result_df) == 10


class TestSyntheticDataGeneratorModelRegistry:
    """Test model save/retrieval."""

    def test_save_model(self):
        """Test saving model metadata."""
        generator = SyntheticDataGenerator()
        model_info = {'model_type': 'Gaussian', 'rows': 100}
        
        model_id = generator.save_model(model_info, '/tmp/model')
        
        assert model_id in generator.models
        assert generator.models[model_id] == model_info

    def test_get_model_info(self):
        """Test retrieving model metadata."""
        generator = SyntheticDataGenerator()
        model_info = {'model_type': 'CTGAN', 'epochs': 100}
        model_id = generator.save_model(model_info, '/tmp/model')
        
        retrieved = generator.get_model_info(model_id)
        
        assert retrieved == model_info

    def test_get_nonexistent_model(self):
        """Test retrieving nonexistent model."""
        generator = SyntheticDataGenerator()
        
        result = generator.get_model_info('nonexistent')
        
        assert result is None
