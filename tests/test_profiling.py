"""
Comprehensive Tests for Data Profiling Module
"""
import pytest
import pandas as pd
import numpy as np
from app.profiling import DataProfiler


class TestDataProfilerProfile:
    """Test main profile method."""

    def test_profile_small_dataframe(self, sample_df):
        """Test profiling small DataFrame."""
        profiler = DataProfiler()
        profile = profiler.profile(sample_df)
        
        assert 'overview' in profile
        assert 'columns' in profile
        assert 'missing_values' in profile
        assert 'duplicates' in profile
        assert 'correlations' in profile
        assert 'data_quality' in profile
        assert 'recommendations' in profile

    def test_profile_large_dataframe(self, large_df):
        """Test profiling large DataFrame with sampling."""
        profiler = DataProfiler()
        profile = profiler.profile(large_df, sample_size=1000)
        
        assert 'overview' in profile
        # Should use sampling for large DataFrames
        assert profile['overview']['total_rows'] == len(large_df)

    def test_profile_preserves_columns(self, sample_df):
        """Test that profile analyzes all columns."""
        profiler = DataProfiler()
        profile = profiler.profile(sample_df)
        
        assert len(profile['columns']) == len(sample_df.columns)


class TestDataProfilerOverview:
    """Test overview generation."""

    def test_overview_basic(self, sample_df):
        """Test basic overview generation."""
        profiler = DataProfiler()
        overview = profiler._get_overview(sample_df)
        
        assert 'total_rows' in overview
        assert 'total_columns' in overview
        assert 'memory_usage_bytes' in overview
        assert overview['total_rows'] == 5
        assert overview['total_columns'] == 5

    def test_overview_column_types(self, sample_df):
        """Test overview column type counting."""
        profiler = DataProfiler()
        overview = profiler._get_overview(sample_df)
        
        assert 'numeric_columns' in overview
        assert 'categorical_columns' in overview
        assert overview['numeric_columns'] == 2  # age, salary
        assert overview['categorical_columns'] == 3  # name, city, department


class TestDataProfilerColumnProfiles:
    """Test column profile generation."""

    def test_numeric_column_profile(self):
        """Test profiling numeric column."""
        profiler = DataProfiler()
        df = pd.DataFrame({
            'a': [1.0, 2.0, 3.0, 4.0, 5.0]
        })
        profiles = profiler._get_column_profiles(df)
        
        assert 'a' in profiles
        assert profiles['a']['type'] == 'numeric'
        assert 'stats' in profiles['a']
        assert 'mean' in profiles['a']['stats']
        assert 'std' in profiles['a']['stats']

    def test_categorical_column_profile(self):
        """Test profiling categorical column."""
        profiler = DataProfiler()
        df = pd.DataFrame({
            'category': ['A', 'B', 'C', 'A', 'B']
        })
        profiles = profiler._get_column_profiles(df)

        assert 'category' in profiles
        assert profiles['category']['type'] == 'categorical'
        assert 'top_values' in profiles['category']

    def test_column_profile_with_nulls(self):
        """Test profiling column with nulls."""
        profiler = DataProfiler()
        df = pd.DataFrame({
            'a': [1, 2, None, 4, None]
        })
        profiles = profiler._get_column_profiles(df)
        
        assert profiles['a']['null_count'] == 2
        assert profiles['a']['null_percentage'] == 40.0


class TestDataProfilerMissingValues:
    """Test missing values analysis."""

    def test_missing_values_report(self, df_with_nulls):
        """Test missing values report."""
        profiler = DataProfiler()
        report = profiler._get_missing_values(df_with_nulls)
        
        assert 'total_nulls' in report
        assert 'null_percentage' in report
        assert 'columns_with_nulls' in report
        assert report['total_nulls'] > 0

    def test_missing_values_patterns(self):
        """Test missing value pattern classification."""
        profiler = DataProfiler()
        # Create DataFrame with >50% nulls in one column
        df = pd.DataFrame({
            'a': [1.0, np.nan, np.nan, np.nan, np.nan],  # 80% null
            'b': [1.0, 2.0, 3.0, 4.0, 5.0]  # 0% null
        })
        report = profiler._get_missing_values(df)

        assert 'missing_patterns' in report
        assert 'high_missing' in report['missing_patterns']['a']

    def test_no_missing_values(self, sample_df):
        """Test report with no missing values."""
        profiler = DataProfiler()
        report = profiler._get_missing_values(sample_df)
        
        assert report['total_nulls'] == 0
        assert report['columns_with_nulls'] == 0


class TestDataProfilerDuplicates:
    """Test duplicate analysis."""

    def test_duplicates_report(self, df_with_duplicates):
        """Test duplicates report."""
        profiler = DataProfiler()
        report = profiler._get_duplicates_info(df_with_duplicates)
        
        assert 'duplicate_rows' in report
        assert 'duplicate_percentage' in report
        assert report['duplicate_rows'] > 0

    def test_no_duplicates(self, sample_df):
        """Test report with no duplicates."""
        profiler = DataProfiler()
        report = profiler._get_duplicates_info(sample_df)
        
        assert report['duplicate_rows'] == 0


class TestDataProfilerCorrelations:
    """Test correlation analysis."""

    def test_correlations_report(self):
        """Test correlations report."""
        profiler = DataProfiler()
        df = pd.DataFrame({
            'a': [1, 2, 3, 4, 5],
            'b': [2, 4, 6, 8, 10],  # Perfectly correlated
            'c': [5, 3, 1, 4, 2]
        })
        report = profiler._get_correlations(df)
        
        assert 'correlation_matrix' in report
        assert 'high_correlations' in report
        # a and b should be highly correlated
        assert len(report['high_correlations']) > 0

    def test_insufficient_numeric_columns(self):
        """Test with insufficient numeric columns."""
        profiler = DataProfiler()
        df = pd.DataFrame({
            'category': ['A', 'B', 'C']
        })
        report = profiler._get_correlations(df)
        
        assert 'note' in report


class TestDataProfilerQualityScore:
    """Test data quality scoring."""

    def test_quality_score_perfect(self):
        """Test quality score for perfect data."""
        profiler = DataProfiler()
        df = pd.DataFrame({
            'a': [1, 2, 3, 4, 5],
            'b': ['x', 'y', 'z', 'w', 'v']
        })
        score = profiler._get_data_quality_score(df)
        
        assert score['overall_score'] == 100.0
        assert score['grade'] == 'A'

    def test_quality_score_with_nulls(self, df_with_nulls):
        """Test quality score with nulls."""
        profiler = DataProfiler()
        score = profiler._get_data_quality_score(df_with_nulls)
        
        assert score['overall_score'] < 100.0
        assert 'completeness' in score['scores']

    def test_quality_score_with_duplicates(self, df_with_duplicates):
        """Test quality score with duplicates."""
        profiler = DataProfiler()
        score = profiler._get_data_quality_score(df_with_duplicates)
        
        assert score['scores']['uniqueness'] < 100.0

    def test_grade_a(self):
        """Test grade A assignment."""
        profiler = DataProfiler()
        assert profiler._get_grade(95) == 'A'

    def test_grade_b(self):
        """Test grade B assignment."""
        profiler = DataProfiler()
        assert profiler._get_grade(85) == 'B'

    def test_grade_c(self):
        """Test grade C assignment."""
        profiler = DataProfiler()
        assert profiler._get_grade(75) == 'C'

    def test_grade_d(self):
        """Test grade D assignment."""
        profiler = DataProfiler()
        assert profiler._get_grade(65) == 'D'

    def test_grade_f(self):
        """Test grade F assignment."""
        profiler = DataProfiler()
        assert profiler._get_grade(50) == 'F'


class TestDataProfilerRecommendations:
    """Test recommendation generation."""

    def test_recommendations_for_nulls(self, df_with_nulls):
        """Test recommendations for null values."""
        profiler = DataProfiler()
        recs = profiler._get_recommendations(df_with_nulls)
        
        assert len(recs) > 0
        assert any('null' in rec.lower() or 'imputation' in rec.lower() for rec in recs)

    def test_recommendations_for_duplicates(self, df_with_duplicates):
        """Test recommendations for duplicates."""
        profiler = DataProfiler()
        recs = profiler._get_recommendations(df_with_duplicates)
        
        assert any('duplicate' in rec.lower() for rec in recs)

    def test_recommendations_clean_data(self):
        """Test recommendations for clean data."""
        profiler = DataProfiler()
        df = pd.DataFrame({
            'a': [1, 2, 3, 4, 5],
            'b': ['x', 'y', 'z', 'w', 'v']
        })
        recs = profiler._get_recommendations(df)
        
        assert any('good' in rec.lower() for rec in recs)


class TestDataProfilerSummaryStats:
    """Test summary statistics."""

    def test_summary_stats(self, sample_df):
        """Test summary statistics generation."""
        profiler = DataProfiler()
        stats = profiler.get_summary_stats(sample_df)
        
        assert 'shape' in stats
        assert 'rows' in stats
        assert 'columns' in stats
        assert 'memory_mb' in stats
        assert 'null_count' in stats
        assert 'duplicate_rows' in stats
        assert 'numeric_columns' in stats
        assert 'categorical_columns' in stats
        
        assert stats['rows'] == 5
        assert stats['columns'] == 5
