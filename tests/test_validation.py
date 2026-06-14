"""
Comprehensive Tests for Data Validation Module
"""
import pytest
import pandas as pd
import numpy as np
from app.validation import DataValidator


class TestDataValidatorDistributions:
    """Test distribution comparison."""

    @pytest.fixture
    def similar_dfs(self):
        """Create two similar DataFrames."""
        np.random.seed(42)
        df1 = pd.DataFrame({
            'numeric': np.random.normal(50, 10, 100),
            'category': np.random.choice(['A', 'B', 'C'], 100)
        })
        df2 = pd.DataFrame({
            'numeric': np.random.normal(51, 11, 100),
            'category': np.random.choice(['A', 'B', 'C'], 100)
        })
        return df1, df2

    @pytest.fixture
    def different_dfs(self):
        """Create two very different DataFrames."""
        df1 = pd.DataFrame({
            'numeric': [1, 2, 3, 4, 5],
            'category': ['A', 'A', 'A', 'A', 'A']
        })
        df2 = pd.DataFrame({
            'numeric': [100, 200, 300, 400, 500],
            'category': ['X', 'Y', 'Z', 'X', 'Y']
        })
        return df1, df2

    def test_compare_similar_distributions(self, similar_dfs):
        """Test comparing similar distributions."""
        validator = DataValidator()
        df1, df2 = similar_dfs
        
        result = validator.compare_distributions(df1, df2)
        
        assert 'numeric_columns' in result
        assert 'categorical_columns' in result
        assert 'overall_similarity' in result
        # Should have high similarity
        assert result['overall_similarity'] > 50

    def test_compare_different_distributions(self, different_dfs):
        """Test comparing very different distributions."""
        validator = DataValidator()
        df1, df2 = different_dfs
        
        result = validator.compare_distributions(df1, df2)
        
        # Should have low similarity
        assert result['overall_similarity'] < 50

    def test_compare_specific_columns(self):
        """Test comparing specific columns only."""
        validator = DataValidator()
        np.random.seed(42)
        df1 = pd.DataFrame({
            'a': np.random.normal(50, 10, 100),
            'b': np.random.normal(50, 10, 100)
        })
        df2 = pd.DataFrame({
            'a': np.random.normal(51, 11, 100),
            'b': np.random.normal(100, 20, 100)
        })
        
        result = validator.compare_distributions(df1, df2, columns=['a'])
        
        assert 'a' in result['numeric_columns']
        assert 'b' not in result['numeric_columns']


class TestDataValidatorNumeric:
    """Test numeric distribution comparison."""

    def test_ks_test_similar(self):
        """Test KS test on similar distributions."""
        validator = DataValidator()
        np.random.seed(42)
        real = pd.Series(np.random.normal(50, 10, 200))
        synthetic = pd.Series(np.random.normal(50, 10, 200))
        
        result = validator._compare_numeric_distribution(real, synthetic)
        
        assert 'ks_test' in result
        assert 'similarity_score' in result
        # Should pass KS test (similar distributions)
        assert result['ks_test']['passed'] or result['similarity_score'] > 0.7

    def test_ks_test_different(self):
        """Test KS test on different distributions."""
        validator = DataValidator()
        real = pd.Series([1, 2, 3, 4, 5] * 20)
        synthetic = pd.Series([100, 200, 300, 400, 500] * 20)
        
        result = validator._compare_numeric_distribution(real, synthetic)
        
        # Should fail KS test
        assert result['ks_test']['passed'] is False
        assert result['similarity_score'] < 0.3

    def test_t_test(self):
        """Test T-test comparison."""
        validator = DataValidator()
        np.random.seed(42)
        real = pd.Series(np.random.normal(50, 10, 200))
        synthetic = pd.Series(np.random.normal(50, 10, 200))
        
        result = validator._compare_numeric_distribution(real, synthetic)
        
        assert 't_test' in result
        assert 'statistic' in result['t_test']
        assert 'p_value' in result['t_test']


class TestDataValidatorCategorical:
    """Test categorical distribution comparison."""

    def test_compare_similar_categorical(self):
        """Test comparing similar categorical distributions."""
        validator = DataValidator()
        real = pd.Series(['A'] * 50 + ['B'] * 30 + ['C'] * 20)
        synthetic = pd.Series(['A'] * 48 + ['B'] * 32 + ['C'] * 20)
        
        result = validator._compare_categorical_distribution(real, synthetic)
        
        assert 'similarity_score' in result
        assert result['similarity_score'] > 0.8

    def test_compare_different_categorical(self):
        """Test comparing different categorical distributions."""
        validator = DataValidator()
        real = pd.Series(['A'] * 80 + ['B'] * 20)
        synthetic = pd.Series(['X'] * 50 + ['Y'] * 50)
        
        result = validator._compare_categorical_distribution(real, synthetic)
        
        # Should have low similarity
        assert result['similarity_score'] < 0.5

    def test_js_divergence(self):
        """Test Jensen-Shannon divergence calculation."""
        validator = DataValidator()
        p = np.array([0.5, 0.3, 0.2])
        q = np.array([0.5, 0.3, 0.2])
        
        js_div = validator._jensen_shannon_divergence(p, q)
        
        # Identical distributions should have 0 divergence
        assert js_div < 0.01


class TestDataValidatorCorrelations:
    """Test correlation comparison."""

    def test_compare_correlations(self):
        """Test correlation matrix comparison."""
        validator = DataValidator()
        np.random.seed(42)
        
        # Create correlated data
        real = pd.DataFrame({
            'a': np.random.randn(100),
            'b': np.random.randn(100)
        })
        synthetic = real.copy()
        
        result = validator.compare_correlations(real, synthetic)
        
        assert 'correlation_similarity' in result
        # Identical data should have 100% similarity
        assert result['correlation_similarity'] > 99

    def test_compare_different_correlations(self):
        """Test comparing different correlation structures."""
        validator = DataValidator()
        np.random.seed(42)
        
        real = pd.DataFrame({
            'a': np.random.randn(100),
            'b': np.random.randn(100) * 2 + np.random.randn(100)
        })
        synthetic = pd.DataFrame({
            'a': np.random.randn(100),
            'b': -np.random.randn(100) * 2  # Negative correlation
        })
        
        result = validator.compare_correlations(real, synthetic)
        
        # Should have some difference
        assert 'mean_absolute_difference' in result


class TestDataValidatorMLUtility:
    """Test ML utility testing."""

    def test_ml_utility_classification(self):
        """Test ML utility for classification."""
        validator = DataValidator()
        np.random.seed(42)
        
        real = pd.DataFrame({
            'feature1': np.random.randn(100),
            'feature2': np.random.randn(100),
            'target': np.random.choice([0, 1], 100)
        })
        synthetic = real.copy()
        
        result = validator.ml_utility_test(
            real,
            synthetic,
            target_column='target',
            n_folds=3
        )
        
        assert 'cv_mean_score' in result
        assert 'utility_ratio' in result
        # Identical data should have good utility
        assert result['cv_mean_score'] > 0.3

    def test_ml_utility_regression(self):
        """Test ML utility for regression."""
        validator = DataValidator()
        np.random.seed(42)
        
        real = pd.DataFrame({
            'feature1': np.random.randn(100),
            'feature2': np.random.randn(100),
            'target': np.random.randn(100)
        })
        synthetic = real.copy()
        
        result = validator.ml_utility_test(
            real,
            synthetic,
            target_column='target',
            n_folds=3
        )
        
        assert 'cv_mean_score' in result


class TestDataValidatorReport:
    """Test validation report generation."""

    def test_full_validation_report(self, real_vs_synthetic_dfs):
        """Test generating full validation report."""
        validator = DataValidator()
        real, synthetic = real_vs_synthetic_dfs
        
        report = validator.get_validation_report(real, synthetic)
        
        assert 'dataset_info' in report
        assert 'distribution_comparison' in report
        assert 'correlation_comparison' in report
        assert 'overall_quality_score' in report
        assert 'quality_grade' in report

    def test_validation_report_with_target(self, real_vs_synthetic_dfs):
        """Test validation report with ML utility test."""
        validator = DataValidator()
        real, synthetic = real_vs_synthetic_dfs
        
        report = validator.get_validation_report(
            real,
            synthetic,
            target_column='category'
        )
        
        assert 'ml_utility_test' in report

    def test_quality_grade_excellent(self):
        """Test excellent quality grade."""
        validator = DataValidator()
        grade = validator._get_quality_grade(95)
        assert grade == "Excellent"

    def test_quality_grade_good(self):
        """Test good quality grade."""
        validator = DataValidator()
        grade = validator._get_quality_grade(80)
        assert grade == "Good"

    def test_quality_grade_fair(self):
        """Test fair quality grade."""
        validator = DataValidator()
        grade = validator._get_quality_grade(65)
        assert grade == "Fair"

    def test_quality_grade_poor(self):
        """Test poor quality grade."""
        validator = DataValidator()
        grade = validator._get_quality_grade(50)
        assert grade == "Poor"

    def test_quality_grade_very_poor(self):
        """Test very poor quality grade."""
        validator = DataValidator()
        grade = validator._get_quality_grade(30)
        assert grade == "Very Poor"
