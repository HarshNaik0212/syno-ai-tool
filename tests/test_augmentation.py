"""
Comprehensive Tests for Data Augmentation Module
"""
import pytest
import pandas as pd
import numpy as np
from app.augmentation import DataAugmenter
from app.utils.exceptions import DataFormatException


class TestDataAugmenterSample:
    """Test sampling methods."""

    @pytest.fixture
    def sample_df(self):
        """Create sample DataFrame."""
        return pd.DataFrame({
            'id': range(100),
            'value': np.random.randn(100),
            'category': np.random.choice(['A', 'B', 'C'], 100)
        })

    def test_random_sample(self, sample_df):
        """Test random sampling."""
        augmenter = DataAugmenter()
        result = augmenter.sample(sample_df, num_rows=20, method='random')
        
        assert len(result) == 20

    def test_random_sample_with_replacement(self, sample_df):
        """Test random sampling with replacement (more rows than available)."""
        augmenter = DataAugmenter()
        result = augmenter.sample(sample_df, num_rows=200, method='random')
        
        assert len(result) == 200

    def test_stratified_sample(self, sample_df):
        """Test stratified sampling."""
        augmenter = DataAugmenter()
        result = augmenter.sample(
            sample_df,
            num_rows=30,
            method='stratified',
            column='category'
        )
        
        assert len(result) == 30

    def test_stratified_no_column(self, sample_df):
        """Test stratified sampling without column raises error."""
        augmenter = DataAugmenter()
        
        with pytest.raises(DataFormatException):
            augmenter.sample(sample_df, num_rows=20, method='stratified')

    def test_stratified_invalid_column(self, sample_df):
        """Test stratified sampling with invalid column raises error."""
        augmenter = DataAugmenter()
        
        with pytest.raises(DataFormatException):
            augmenter.sample(sample_df, num_rows=20, method='stratified', column='nonexistent')

    def test_head_sample(self, sample_df):
        """Test head sampling."""
        augmenter = DataAugmenter()
        result = augmenter.sample(sample_df, num_rows=10, method='head')
        
        assert len(result) == 10
        assert list(result['id']) == list(range(10))

    def test_tail_sample(self, sample_df):
        """Test tail sampling."""
        augmenter = DataAugmenter()
        result = augmenter.sample(sample_df, num_rows=10, method='tail')
        
        assert len(result) == 10
        assert list(result['id']) == list(range(90, 100))

    def test_unknown_sample_method(self, sample_df):
        """Test unknown sampling method raises error."""
        augmenter = DataAugmenter()
        
        with pytest.raises(DataFormatException):
            augmenter.sample(sample_df, num_rows=20, method='unknown')


class TestDataAugmenterSMOTE:
    """Test SMOTE augmentation."""

    @pytest.fixture
    def imbalanced_df(self):
        """Create imbalanced DataFrame."""
        # 90 class 0, 10 class 1
        df = pd.DataFrame({
            'a': np.random.randn(100),
            'b': np.random.randn(100),
            'target': [0] * 90 + [1] * 10
        })
        return df

    def test_smote_basic(self, imbalanced_df):
        """Test basic SMOTE augmentation."""
        augmenter = DataAugmenter()
        result = augmenter.smote(imbalanced_df, target_column='target')
        
        # Should have more rows than original
        assert len(result) >= len(imbalanced_df)

    def test_smote_preserves_columns(self, imbalanced_df):
        """Test SMOTE preserves column structure."""
        augmenter = DataAugmenter()
        result = augmenter.smote(imbalanced_df, target_column='target')
        
        assert set(result.columns) == set(imbalanced_df.columns)

    def test_smote_custom_strategy(self, imbalanced_df):
        """Test SMOTE with custom sampling strategy."""
        augmenter = DataAugmenter()
        result = augmenter.smote(
            imbalanced_df,
            target_column='target',
            sampling_strategy=0.5
        )
        
        assert len(result) >= len(imbalanced_df)


class TestDataAugmenterNoise:
    """Test noise addition."""

    @pytest.fixture
    def numeric_df(self):
        """Create numeric DataFrame."""
        return pd.DataFrame({
            'a': [10.0, 20.0, 30.0, 40.0, 50.0],
            'b': [100.0, 200.0, 300.0, 400.0, 500.0],
            'c': [1.0, 2.0, 3.0, 4.0, 5.0]
        })

    def test_gaussian_noise(self, numeric_df):
        """Test adding Gaussian noise."""
        augmenter = DataAugmenter()
        result = augmenter.add_noise(numeric_df, noise_level=0.1, noise_type='gaussian')
        
        assert len(result) == len(numeric_df)
        # Values should be slightly different
        assert not np.allclose(result['a'].values, numeric_df['a'].values)

    def test_uniform_noise(self, numeric_df):
        """Test adding Uniform noise."""
        augmenter = DataAugmenter()
        result = augmenter.add_noise(numeric_df, noise_level=0.1, noise_type='uniform')
        
        assert len(result) == len(numeric_df)

    def test_laplace_noise(self, numeric_df):
        """Test adding Laplace noise."""
        augmenter = DataAugmenter()
        result = augmenter.add_noise(numeric_df, noise_level=0.1, noise_type='laplace')
        
        assert len(result) == len(numeric_df)

    def test_noise_specific_columns(self, numeric_df):
        """Test adding noise to specific columns."""
        augmenter = DataAugmenter()
        result = augmenter.add_noise(
            numeric_df,
            columns=['a'],
            noise_level=0.1
        )
        
        # Column 'a' should change
        assert not np.allclose(result['a'].values, numeric_df['a'].values)
        # Column 'b' should remain same
        assert np.allclose(result['b'].values, numeric_df['b'].values)

    def test_noise_unknown_type(self, numeric_df):
        """Test unknown noise type raises error."""
        augmenter = DataAugmenter()
        
        with pytest.raises(DataFormatException):
            augmenter.add_noise(numeric_df, noise_type='unknown')

    def test_noise_zero_std_column(self):
        """Test noise addition to column with zero std."""
        df = pd.DataFrame({
            'a': [5.0, 5.0, 5.0, 5.0, 5.0],
            'b': [1.0, 2.0, 3.0, 4.0, 5.0]
        })
        
        augmenter = DataAugmenter()
        result = augmenter.add_noise(df, noise_level=0.1)
        
        # Column with zero std should remain unchanged
        assert (result['a'] == 5.0).all()


class TestDataAugmenterSynthetic:
    """Test synthetic augmentation."""

    @pytest.fixture
    def small_df(self):
        """Create small DataFrame."""
        return pd.DataFrame({
            'a': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            'b': [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
            'target': [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]
        })

    def test_augment_with_noise(self, small_df):
        """Test augmentation with noise method."""
        augmenter = DataAugmenter()
        result = augmenter.augment_with_synthetic(
            small_df,
            num_synthetic=20,
            method='noise'
        )
        
        assert len(result) == len(small_df) + 20

    def test_augment_interpolation(self, small_df):
        """Test augmentation with interpolation."""
        augmenter = DataAugmenter()
        result = augmenter.augment_with_synthetic(
            small_df,
            num_synthetic=10,
            method='interpolation'
        )
        
        assert len(result) == len(small_df) + 10

    def test_augment_unknown_method(self, small_df):
        """Test unknown augmentation method."""
        augmenter = DataAugmenter()
        
        with pytest.raises(DataFormatException):
            augmenter.augment_with_synthetic(
                small_df,
                num_synthetic=10,
                method='unknown'
            )


class TestDataAugmenterBootstrap:
    """Test bootstrap sampling."""

    @pytest.fixture
    def sample_df(self):
        """Create sample DataFrame."""
        return pd.DataFrame({
            'a': [1, 2, 3, 4, 5],
            'b': [10, 20, 30, 40, 50]
        })

    def test_bootstrap_default(self, sample_df):
        """Test bootstrap with default parameters."""
        augmenter = DataAugmenter()
        samples = augmenter.bootstrap(sample_df, n_iterations=10)
        
        assert len(samples) == 10
        assert all(len(s) == len(sample_df) for s in samples)

    def test_bootstrap_custom_size(self, sample_df):
        """Test bootstrap with custom sample size."""
        augmenter = DataAugmenter()
        samples = augmenter.bootstrap(
            sample_df,
            n_iterations=5,
            sample_size=20
        )
        
        assert len(samples) == 5
        assert all(len(s) == 20 for s in samples)
