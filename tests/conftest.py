"""
Test Configuration - Shared Fixtures
"""
import pytest
import pytest_asyncio
import asyncio
import json
import os
from datetime import datetime
from pathlib import Path
import pandas as pd
import numpy as np
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.engine import session_manager
from app.models.database import db

# Test data paths
TEST_DIR = Path(__file__).parent
SAMPLE_CSV = TEST_DIR / "iris.csv"
SAMPLE_PARQUET = TEST_DIR / "iris.parquet"
SAMPLE_EXCEL = TEST_DIR / "iris.xlsx"
TITANIC_CSV = TEST_DIR / "titanic.csv"
TIPS_CSV = TEST_DIR / "tips.csv"
DIAMONDS_CSV = TEST_DIR / "diamonds.csv"
MPG_CSV = TEST_DIR / "mpg.csv"
PENGUINS_CSV = TEST_DIR / "penguins.csv"

# JSON test results storage
_test_results = []


# Configure pytest-asyncio
pytest_plugins = ('pytest_asyncio',)


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    # Close all pending tasks before closing loop
    pending = asyncio.all_tasks(loop)
    for task in pending:
        task.cancel()
    loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
    loop.close()


@pytest.fixture
def client():
    """Create synchronous FastAPI test client (isolates DB per test)."""
    with TestClient(app) as test_client:
        yield test_client
    # Cleanup after each test
    session_manager.sessions.clear()
    session_manager.dataframes.clear()


@pytest.fixture
def sample_df():
    """Create simple sample DataFrame."""
    return pd.DataFrame({
        'name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
        'age': [25, 30, 35, 40, 45],
        'salary': [50000, 60000, 70000, 80000, 90000],
        'city': ['NYC', 'LA', 'NYC', 'SF', 'LA'],
        'department': ['Engineering', 'Sales', 'Engineering', 'Marketing', 'Sales']
    })


@pytest.fixture
def df_with_nulls():
    """Create DataFrame with null values."""
    return pd.DataFrame({
        'a': pd.array([1.0, 2.0, np.nan, 4.0, 5.0, 6.0, np.nan, 8.0], dtype=float),
        'b': pd.array([10.0, np.nan, 30.0, 40.0, 50.0, np.nan, 70.0, 80.0], dtype=float),
        'c': pd.array([np.nan, np.nan, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0], dtype=float),
        'd': ['x', 'y', None, 'w', 'z', None, 'a', 'b']
    })


@pytest.fixture
def df_with_duplicates():
    """Create DataFrame with duplicates."""
    return pd.DataFrame({
        'id': [1, 2, 2, 3, 4, 4, 4, 5],
        'value': ['a', 'b', 'b', 'c', 'd', 'd', 'd', 'e'],
        'num': [10, 20, 20, 30, 40, 40, 40, 50]
    })


@pytest.fixture
def df_with_outliers():
    """Create DataFrame with outliers."""
    # Larger dataset so z-score works properly
    np.random.seed(42)
    data = list(range(50)) + [500, -200]  # 500 and -200 are outliers
    return pd.DataFrame({
        'value': data,
        'category': ['a'] * 52
    })


@pytest.fixture
def df_with_pii():
    """Create DataFrame with PII data."""
    return pd.DataFrame({
        'name': ['Alice', 'Bob', 'Charlie'],
        'email': ['alice@test.com', 'bob@test.com', 'charlie@test.com'],
        'phone': ['123-456-7890', '234-567-8901', '345-678-9012'],
        'ssn': ['123-45-6789', '234-56-7890', '345-67-8901'],
        'age': [25, 30, 35],
        'ip_address': ['192.168.1.1', '10.0.0.1', '172.16.0.1']
    })


@pytest.fixture
def large_df():
    """Create large DataFrame for performance testing."""
    np.random.seed(42)
    n = 10000
    return pd.DataFrame({
        'id': range(n),
        'value1': np.random.randn(n),
        'value2': np.random.uniform(0, 100, n),
        'category': np.random.choice(['A', 'B', 'C', 'D'], n),
        'target': np.random.choice([0, 1], n)
    })


@pytest.fixture
def real_vs_synthetic_dfs():
    """Create real and synthetic DataFrames for comparison."""
    np.random.seed(42)
    real = pd.DataFrame({
        'age': np.random.normal(35, 10, 100),
        'income': np.random.normal(50000, 15000, 100),
        'category': np.random.choice(['A', 'B', 'C'], 100)
    })
    synthetic = pd.DataFrame({
        'age': np.random.normal(36, 11, 100),
        'income': np.random.normal(51000, 16000, 100),
        'category': np.random.choice(['A', 'B', 'C'], 100)
    })
    return real, synthetic


@pytest.fixture
def sample_csv_path():
    """Return sample CSV file path."""
    return str(SAMPLE_CSV)


@pytest.fixture
def sample_parquet_path():
    """Return sample Parquet file path."""
    return str(SAMPLE_PARQUET)


@pytest.fixture
def sample_excel_path():
    """Return sample Excel file path."""
    return str(SAMPLE_EXCEL)


@pytest.fixture
def tmp_session_dir(tmp_path):
    """Create temporary session directory."""
    session_dir = tmp_path / "test_session"
    session_dir.mkdir()
    return session_dir


@pytest.fixture(autouse=True)
def cleanup_session_manager():
    """Clean up session manager after each test."""
    yield
    # Clear all session data
    session_manager.sessions.clear()
    session_manager.dataframes.clear()


def pytest_runtest_logreport(report):
    """Capture test results and store in JSON format."""
    if report.when == 'call' or (report.when == 'setup' and report.failed):
        global _test_results

        test_result = {
            "test_name": report.nodeid,
            "status": report.outcome,
            "duration": report.duration if hasattr(report, 'duration') else 0,
            "timestamp": datetime.now().isoformat(),
            "file": report.location[0] if report.location else "unknown",
            "line": report.location[1] if report.location else 0,
        }

        if report.failed and report.longrepr:
            test_result["error"] = str(report.longrepr)

        _test_results.append(test_result)


def pytest_sessionfinish(session, exitstatus):
    """Save all test results to JSON file when tests complete."""
    global _test_results
    
    if _test_results:
        # Create logs directory if it doesn't exist
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = logs_dir / f"test_results_{timestamp}.json"
        
        # Calculate summary
        total = len(_test_results)
        passed = sum(1 for r in _test_results if r["status"] == "passed")
        failed = sum(1 for r in _test_results if r["status"] == "failed")
        errors = sum(1 for r in _test_results if r["status"] == "error")
        
        # Create summary
        test_report = {
            "summary": {
                "total_tests": total,
                "passed": passed,
                "failed": failed,
                "errors": errors,
                "pass_rate": f"{(passed/total*100):.2f}%" if total > 0 else "0%",
                "exit_code": exitstatus,
                "timestamp": datetime.now().isoformat(),
                "platform": session.config.getoption("platform", default="unknown"),
                "python_version": session.config.getoption("python_version", default="unknown"),
            },
            "tests": _test_results
        }
        
        # Write JSON file
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(test_report, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"\n\n[TEST RESULTS] Saved to: {json_file}")
        print(f"[PASS] Passed: {passed}/{total} ({(passed/total*100):.1f}%)")
        print(f"[FAIL] Failed: {failed}/{total}")
        print(f"[ERROR] Errors: {errors}/{total}")
        
        # Reset for next run
        _test_results = []
