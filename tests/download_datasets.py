"""
Download sample datasets for testing
"""
import urllib.request
import os

TEST_DIR = os.path.dirname(__file__)

DATASETS = {
    "iris.csv": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv",
    "titanic.csv": "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv",
    "tips.csv": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv",
    "diamonds.csv": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/diamonds.csv",
    "mpg.csv": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/mpg.csv",
    "penguins.csv": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv",
}

def download_datasets():
    """Download all sample datasets to tests folder."""
    os.makedirs(TEST_DIR, exist_ok=True)
    
    for filename, url in DATASETS.items():
        filepath = os.path.join(TEST_DIR, filename)
        if not os.path.exists(filepath):
            print(f"Downloading {filename}...")
            urllib.request.urlretrieve(url, filepath)
            print(f"  Saved to {filepath}")
        else:
            print(f"  {filename} already exists")

def create_test_parquet():
    """Create test parquet files from CSV."""
    import pandas as pd
    
    csv_files = ["iris.csv", "titanic.csv", "tips.csv"]
    
    for csv_file in csv_files:
        csv_path = os.path.join(TEST_DIR, csv_file)
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            parquet_file = csv_file.replace(".csv", ".parquet")
            parquet_path = os.path.join(TEST_DIR, parquet_file)
            df.to_parquet(parquet_path, index=False)
            print(f"Created {parquet_file}")

def create_test_excel():
    """Create test Excel file."""
    import pandas as pd
    
    csv_path = os.path.join(TEST_DIR, "iris.csv")
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        excel_path = os.path.join(TEST_DIR, "iris.xlsx")
        df.to_excel(excel_path, index=False)
        print("Created iris.xlsx")

if __name__ == "__main__":
    print("Downloading sample datasets...")
    download_datasets()
    print("\nCreating test files...")
    create_test_parquet()
    create_test_excel()
    print("\nDone! All sample datasets downloaded.")
