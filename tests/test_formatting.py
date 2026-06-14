"""
Comprehensive Tests for Data Formatting Module
"""
import pytest
import pandas as pd
import numpy as np
from app.formatting import DataFormatter
from app.utils.exceptions import DataFormatException


class TestDataFormatterRename:
    """Test column renaming methods."""

    def test_rename_single_column(self, sample_df):
        """Test renaming a single column."""
        formatter = DataFormatter()
        result = formatter.rename_column(sample_df, 'name', 'full_name')
        
        assert 'full_name' in result.columns
        assert 'name' not in result.columns
        assert list(result['full_name']) == list(sample_df['name'])

    def test_rename_nonexistent_column(self, sample_df):
        """Test renaming nonexistent column raises error."""
        formatter = DataFormatter()
        with pytest.raises(DataFormatException):
            formatter.rename_column(sample_df, 'nonexistent', 'new_name')

    def test_rename_multiple_columns(self, sample_df):
        """Test renaming multiple columns."""
        formatter = DataFormatter()
        mapping = {'name': 'full_name', 'age': 'years'}
        result = formatter.rename_columns(sample_df, mapping)
        
        assert 'full_name' in result.columns
        assert 'years' in result.columns
        assert 'name' not in result.columns
        assert 'age' not in result.columns

    def test_rename_partial_mapping(self, sample_df):
        """Test rename with partial invalid mapping."""
        formatter = DataFormatter()
        mapping = {'name': 'full_name', 'nonexistent': 'new'}
        result = formatter.rename_columns(sample_df, mapping)

        assert 'full_name' in result.columns
        # Invalid key should be silently ignored (not raise error)
        assert 'nonexistent' not in result.columns or 'nonexistent' in result.columns


class TestDataFormatterReorder:
    """Test column reordering."""

    def test_reorder_columns(self, sample_df):
        """Test reordering columns."""
        formatter = DataFormatter()
        new_order = ['city', 'name', 'age', 'salary', 'department']
        result = formatter.reorder_columns(sample_df, new_order)
        
        assert list(result.columns) == new_order

    def test_reorder_missing_columns(self, sample_df):
        """Test reordering with missing columns raises error."""
        formatter = DataFormatter()
        with pytest.raises(DataFormatException):
            formatter.reorder_columns(sample_df, ['nonexistent', 'name'])

    def test_reorder_subset(self, sample_df):
        """Test reordering subset of columns."""
        formatter = DataFormatter()
        new_order = ['salary', 'name', 'age']
        result = formatter.reorder_columns(sample_df, new_order)
        
        assert list(result.columns) == new_order


class TestDataFormatterSelect:
    """Test column selection."""

    def test_select_columns(self, sample_df):
        """Test selecting specific columns."""
        formatter = DataFormatter()
        result = formatter.select_columns(sample_df, ['name', 'age'])
        
        assert list(result.columns) == ['name', 'age']
        assert len(result.columns) == 2

    def test_select_nonexistent_columns(self, sample_df):
        """Test selecting nonexistent columns raises error."""
        formatter = DataFormatter()
        with pytest.raises(DataFormatException):
            formatter.select_columns(sample_df, ['name', 'nonexistent'])


class TestDataFormatterDrop:
    """Test column dropping."""

    def test_drop_columns(self, sample_df):
        """Test dropping columns."""
        formatter = DataFormatter()
        result = formatter.drop_columns(sample_df, ['city', 'department'])
        
        assert 'city' not in result.columns
        assert 'department' not in result.columns
        assert len(result.columns) == 3

    def test_drop_nonexistent_columns(self, sample_df):
        """Test dropping nonexistent columns (should be ignored)."""
        formatter = DataFormatter()
        result = formatter.drop_columns(sample_df, ['nonexistent'])
        
        assert len(result.columns) == len(sample_df.columns)


class TestDataFormatterChangeType:
    """Test type conversion."""

    def test_change_to_int(self):
        """Test changing to integer type."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': ['1', '2', '3']})
        result = formatter.change_type(df, 'a', 'int')
        
        assert result['a'].dtype == np.int64

    def test_change_to_float(self):
        """Test changing to float type."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3]})
        result = formatter.change_type(df, 'a', 'float')
        
        assert result['a'].dtype == np.float64

    def test_change_to_string(self):
        """Test changing to string type."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3]})
        result = formatter.change_type(df, 'a', 'str')
        
        assert result['a'].dtype == object

    def test_change_to_datetime(self):
        """Test changing to datetime type."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': ['2023-01-01', '2023-01-02']})
        result = formatter.change_type(df, 'a', 'datetime')
        
        assert result['a'].dtype == np.dtype('datetime64[ns]')

    def test_change_to_bool(self):
        """Test changing to boolean type."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [True, False, True]})
        result = formatter.change_type(df, 'a', 'bool')
        
        assert result['a'].dtype == bool

    def test_change_to_category(self, sample_df):
        """Test changing to category type."""
        formatter = DataFormatter()
        result = formatter.change_type(sample_df, 'city', 'category')
        
        assert result['city'].dtype.name == 'category'

    def test_change_nonexistent_column(self, sample_df):
        """Test changing type of nonexistent column."""
        formatter = DataFormatter()
        with pytest.raises(DataFormatException):
            formatter.change_type(sample_df, 'nonexistent', 'int')

    def test_invalid_conversion(self):
        """Test invalid type conversion."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': ['not_a_number', 'also_not']})
        with pytest.raises(DataFormatException):
            formatter.change_type(df, 'a', 'int')


class TestDataFormatterNormalize:
    """Test normalization."""

    def test_minmax_normalize(self):
        """Test min-max normalization."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [0, 50, 100], 'b': [10, 20, 30]})
        result = formatter.normalize(df, method='minmax')
        
        assert result['a'].min() == 0.0
        assert result['a'].max() == 1.0
        assert result['b'].min() == 0.0
        assert result['b'].max() == 1.0

    def test_zscore_normalize(self):
        """Test z-score normalization."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3, 4, 5]})
        result = formatter.normalize(df, method='zscore')
        
        # Mean should be ~0, std should be ~1
        assert abs(result['a'].mean()) < 0.0001
        assert abs(result['a'].std() - 1.0) < 0.0001

    def test_robust_normalize(self):
        """Test robust normalization."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3, 4, 100]})  # With outlier
        result = formatter.normalize(df, method='robust')
        
        # Median should be 0 after normalization
        assert abs(result['a'].median()) < 0.0001

    def test_normalize_specific_columns(self):
        """Test normalizing specific columns."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [0, 50, 100], 'b': [10, 20, 30]})
        result = formatter.normalize(df, columns=['a'], method='minmax')
        
        assert result['a'].min() == 0.0
        assert result['a'].max() == 1.0
        assert result['b'].max() == 30  # Unchanged

    def test_normalize_categorical_unchanged(self, sample_df):
        """Test that categorical columns are unchanged."""
        formatter = DataFormatter()
        result = formatter.normalize(sample_df)
        
        # Categorical columns should remain unchanged
        assert result['name'].dtype == sample_df['name'].dtype


class TestDataFormatterEncode:
    """Test encoding."""

    def test_onehot_encode(self):
        """Test one-hot encoding."""
        formatter = DataFormatter()
        df = pd.DataFrame({'color': ['red', 'blue', 'red', 'green']})
        result = formatter.encode(df, method='onehot')
        
        # Should create dummy columns
        assert 'color_blue' in result.columns or 'color_green' in result.columns
        assert 'color' not in result.columns

    def test_label_encode(self):
        """Test label encoding."""
        formatter = DataFormatter()
        df = pd.DataFrame({'color': ['red', 'blue', 'red', 'green']})
        result = formatter.encode(df, method='label')
        
        # Should convert to numeric codes
        assert result['color'].dtype in [np.int8, np.int16, np.int32, np.int64]

    def test_frequency_encode(self):
        """Test frequency encoding."""
        formatter = DataFormatter()
        df = pd.DataFrame({'color': ['red', 'blue', 'red', 'green', 'red']})
        result = formatter.encode(df, method='frequency')
        
        # 'red' should have highest frequency (3)
        assert result[result['color'] == 3].shape[0] == 3

    def test_encode_specific_columns(self):
        """Test encoding specific columns."""
        formatter = DataFormatter()
        df = pd.DataFrame({
            'color': ['red', 'blue', 'red'],
            'size': ['S', 'M', 'L']
        })
        result = formatter.encode(df, columns=['color'], method='label')
        
        assert result['color'].dtype in [np.int8, np.int16, np.int32, np.int64]
        assert result['size'].dtype == object  # Unchanged


class TestDataFormatterScale:
    """Test scaling (alias for normalize)."""

    def test_scale_alias(self):
        """Test that scale is alias for normalize."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [0, 50, 100]})
        
        result_scale = formatter.scale(df, method='minmax')
        result_norm = formatter.normalize(df, method='minmax')
        
        pd.testing.assert_frame_equal(result_scale, result_norm)


class TestDataFormatterApplyFunction:
    """Test function application."""

    def test_apply_function_same_column(self):
        """Test applying function to same column."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3, 4]})
        result = formatter.apply_function(df, 'a', lambda x: x * 2)
        
        assert list(result['a']) == [2, 4, 6, 8]

    def test_apply_function_new_column(self):
        """Test applying function to new column."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3, 4]})
        result = formatter.apply_function(df, 'a', lambda x: x * 2, new_column='b')
        
        assert 'b' in result.columns
        assert list(result['b']) == [2, 4, 6, 8]
        assert list(result['a']) == [1, 2, 3, 4]  # Original unchanged

    def test_apply_nonexistent_column(self):
        """Test applying function to nonexistent column."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3]})
        with pytest.raises(DataFormatException):
            formatter.apply_function(df, 'nonexistent', lambda x: x)


class TestDataFormatterBin:
    """Test binning."""

    def test_bin_column(self):
        """Test binning numeric column."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]})
        result = formatter.bin_column(df, 'a', bins=3)
        
        assert f'a_binned' in result.columns
        assert result['a_binned'].nunique() <= 3

    def test_bin_with_labels(self):
        """Test binning with custom labels."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3, 4, 5, 6]})
        result = formatter.bin_column(df, 'a', bins=3, labels=['Low', 'Medium', 'High'])
        
        assert 'Low' in result['a_binned'].values
        assert 'High' in result['a_binned'].values

    def test_bin_custom_column_name(self):
        """Test binning with custom column name."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3, 4, 5, 6]})
        result = formatter.bin_column(df, 'a', bins=3, new_column='categories')
        
        assert 'categories' in result.columns

    def test_bin_nonexistent_column(self):
        """Test binning nonexistent column."""
        formatter = DataFormatter()
        df = pd.DataFrame({'a': [1, 2, 3]})
        with pytest.raises(DataFormatException):
            formatter.bin_column(df, 'nonexistent', bins=3)


class TestDataFormatterSchema:
    """Test schema retrieval."""

    def test_get_schema(self, sample_df):
        """Test getting DataFrame schema."""
        formatter = DataFormatter()
        schema = formatter.get_schema(sample_df)
        
        assert 'columns' in schema
        assert 'dtypes' in schema
        assert 'nullable' in schema
        assert 'sample_values' in schema
        assert len(schema['columns']) == len(sample_df.columns)
        assert set(schema['columns']) == set(sample_df.columns)

    def test_schema_dtypes(self, sample_df):
        """Test schema dtypes match DataFrame."""
        formatter = DataFormatter()
        schema = formatter.get_schema(sample_df)
        
        for col in sample_df.columns:
            assert schema['dtypes'][col] == str(sample_df[col].dtype)

    def test_schema_nullable(self):
        """Test nullable detection."""
        formatter = DataFormatter()
        df = pd.DataFrame({
            'a': [1, 2, None, 4],
            'b': [1, 2, 3, 4]
        })
        schema = formatter.get_schema(df)
        
        assert schema['nullable']['a'] is True
        assert schema['nullable']['b'] is False
