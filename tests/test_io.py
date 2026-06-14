"""
Comprehensive Tests for I/O Module
"""
import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from app.io import DataManager
from app.utils.exceptions import DataUploadException, ExportException


@pytest.mark.asyncio
async def test_load_csv(sample_csv_path):
    """Test loading CSV file."""
    dm = DataManager()
    df = await dm.load_file(sample_csv_path)

    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0
    assert len(df.columns) > 0


@pytest.mark.asyncio
async def test_load_parquet(sample_parquet_path):
    """Test loading Parquet file."""
    dm = DataManager()
    df = await dm.load_file(sample_parquet_path)

    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0


@pytest.mark.asyncio
async def test_load_excel(sample_excel_path):
    """Test loading Excel file."""
    dm = DataManager()
    df = await dm.load_file(sample_excel_path)

    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0


@pytest.mark.asyncio
async def test_load_nonexistent_file():
    """Test loading nonexistent file raises error."""
    dm = DataManager()

    with pytest.raises(DataUploadException):
        await dm.load_file("nonexistent.csv")


@pytest.mark.asyncio
async def test_load_unsupported_format(tmp_path):
    """Test loading unsupported format."""
    dm = DataManager()
    file_path = tmp_path / "test.txt"
    file_path.write_text("test")

    with pytest.raises(DataUploadException):
        await dm.load_file(str(file_path))


@pytest.mark.asyncio
async def test_save_csv(tmp_path):
    """Test saving CSV file."""
    dm = DataManager(storage_path=str(tmp_path))
    sample_df = pd.DataFrame({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})
    file_id, file_path = await dm.save_file(sample_df, format='csv')

    assert Path(file_path).exists()
    assert file_path.endswith('.csv')


@pytest.mark.asyncio
async def test_save_parquet(tmp_path):
    """Test saving Parquet file."""
    dm = DataManager(storage_path=str(tmp_path))
    sample_df = pd.DataFrame({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})
    file_id, file_path = await dm.save_file(sample_df, format='parquet')

    assert Path(file_path).exists()
    assert file_path.endswith('.parquet')


@pytest.mark.asyncio
async def test_save_excel(tmp_path):
    """Test saving Excel file."""
    dm = DataManager(storage_path=str(tmp_path))
    sample_df = pd.DataFrame({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})
    file_id, file_path = await dm.save_file(sample_df, format='excel')

    assert Path(file_path).exists()
    assert file_path.endswith('.excel')


@pytest.mark.asyncio
async def test_save_json(tmp_path):
    """Test saving JSON file."""
    dm = DataManager(storage_path=str(tmp_path))
    sample_df = pd.DataFrame({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})
    file_id, file_path = await dm.save_file(sample_df, format='json')

    assert Path(file_path).exists()
    assert file_path.endswith('.json')


@pytest.mark.asyncio
async def test_save_with_session_id(tmp_path):
    """Test saving with session ID."""
    dm = DataManager(storage_path=str(tmp_path))
    sample_df = pd.DataFrame({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})
    file_id, file_path = await dm.save_file(
        sample_df,
        format='csv',
        session_id='test_session'
    )

    assert Path(file_path).exists()
    assert 'test_session' in file_path


@pytest.mark.asyncio
async def test_save_unsupported_format(tmp_path):
    """Test saving unsupported format raises error."""
    dm = DataManager(storage_path=str(tmp_path))
    sample_df = pd.DataFrame({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})

    with pytest.raises(ExportException):
        await dm.save_file(sample_df, format='xml')


@pytest.mark.asyncio
async def test_csv_to_parquet(sample_csv_path, tmp_path):
    """Test converting CSV to Parquet."""
    dm = DataManager(storage_path=str(tmp_path))
    output_path = str(tmp_path / "output.parquet")

    result = await dm.convert_format(
        sample_csv_path,
        output_format='parquet',
        output_path=output_path
    )

    assert Path(result).exists()


@pytest.mark.asyncio
async def test_parquet_to_csv(sample_parquet_path, tmp_path):
    """Test converting Parquet to CSV."""
    dm = DataManager(storage_path=str(tmp_path))
    output_path = str(tmp_path / "output.csv")

    result = await dm.convert_format(
        sample_parquet_path,
        output_format='csv',
        output_path=output_path
    )

    assert Path(result).exists()


@pytest.mark.asyncio
async def test_concat_files(tmp_path):
    """Test concatenating files."""
    dm = DataManager()

    df1 = pd.DataFrame({'a': [1, 2], 'b': ['x', 'y']})
    df2 = pd.DataFrame({'a': [3, 4], 'b': ['z', 'w']})

    file1 = tmp_path / "file1.csv"
    file2 = tmp_path / "file2.csv"
    df1.to_csv(file1, index=False)
    df2.to_csv(file2, index=False)

    result = await dm.merge_files([str(file1), str(file2)], how='concat')

    assert len(result) == 4
    assert list(result.columns) == ['a', 'b']


@pytest.mark.asyncio
async def test_join_files(tmp_path):
    """Test joining files."""
    dm = DataManager()

    df1 = pd.DataFrame({'id': [1, 2], 'name': ['Alice', 'Bob']})
    df2 = pd.DataFrame({'id': [1, 2], 'age': [25, 30]})

    file1 = tmp_path / "file1.csv"
    file2 = tmp_path / "file2.csv"
    df1.to_csv(file1, index=False)
    df2.to_csv(file2, index=False)

    result = await dm.merge_files([str(file1), str(file2)], how='join', on='id')

    assert len(result) == 2
    assert 'name' in result.columns
    assert 'age' in result.columns


@pytest.mark.asyncio
async def test_merge_empty_list():
    """Test merging empty file list raises error."""
    dm = DataManager()

    with pytest.raises(DataUploadException):
        await dm.merge_files([])


@pytest.mark.asyncio
async def test_upload_csv_file(tmp_path):
    """Test uploading CSV file content."""
    dm = DataManager(storage_path=str(tmp_path))

    csv_content = b"name,age\nAlice,25\nBob,30\n"
    files = [("test.csv", csv_content)]

    result = await dm.upload_files(files, session_id="test_session")

    assert len(result) == 1
    assert result[0]['format'] == 'csv'
    assert result[0]['rows'] == 2
    assert result[0]['columns'] == 2


@pytest.mark.asyncio
async def test_upload_multiple_files(tmp_path):
    """Test uploading multiple files."""
    dm = DataManager(storage_path=str(tmp_path))

    csv_content = b"a,b\n1,2\n"
    parquet_df = pd.DataFrame({'x': [1, 2], 'y': [3, 4]})
    parquet_path = tmp_path / "temp.parquet"
    parquet_df.to_parquet(parquet_path)

    files = [
        ("test.csv", csv_content),
        ("test.parquet", parquet_path.read_bytes())
    ]

    result = await dm.upload_files(files, session_id="test_session")

    assert len(result) == 2


def test_get_file_info(sample_csv_path):
    """Test getting file information."""
    dm = DataManager()
    info = dm.get_file_info(sample_csv_path)

    assert 'path' in info
    assert 'size_bytes' in info
    assert 'size_mb' in info
    assert 'format' in info
    assert info['format'] == 'csv'


def test_get_file_info_nonexistent():
    """Test getting info for nonexistent file."""
    dm = DataManager()
    info = dm.get_file_info("nonexistent.csv")

    assert 'error' in info


@pytest.mark.asyncio
async def test_cleanup_session(tmp_path):
    """Test cleaning up session files."""
    dm = DataManager(storage_path=str(tmp_path))

    # Create session directory
    session_dir = tmp_path / "test_session"
    session_dir.mkdir()
    (session_dir / "file.csv").write_text("test")

    await dm.cleanup_session("test_session")

    assert not session_dir.exists()
