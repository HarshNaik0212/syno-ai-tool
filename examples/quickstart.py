"""
Syno AI - Quick Start Example

This script demonstrates how to use Syno AI programmatically.
"""
import requests
import time

# Configuration
BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api/v1"


def main():
    """Demonstrate Syno AI usage."""
    
    # 1. Create a session
    print("📋 Creating session...")
    response = requests.post(f"{API_URL}/session/create")
    session_data = response.json()
    session_id = session_data["session_id"]
    print(f"✅ Session created: {session_id}")
    
    # 2. Upload a sample dataset
    print("\n📤 Uploading sample data...")
    
    # Create sample CSV content
    csv_content = """name,age,salary,city,is_active
Alice,25,50000,NYC,True
Bob,30,60000,LA,True
Charlie,35,70000,SF,False
David,40,80000,Chicago,True
Eve,28,55000,NYC,False
Frank,45,95000,LA,True
Grace,32,72000,SF,True
Henry,38,85000,Chicago,False
"""
    
    files = {"files": ("sample_data.csv", csv_content, "text/csv")}
    response = requests.post(
        f"{API_URL}/upload",
        files=files,
        params={"session_id": session_id},
    )
    upload_data = response.json()
    print(f"✅ Uploaded {len(upload_data['files'])} file(s)")
    
    # 3. Send chat commands
    print("\n💬 Sending chat commands...")
    
    # Command 1: Show statistics
    print("\n📊 Request: 'show me summary statistics'")
    response = requests.post(
        f"{API_URL}/chat",
        json={"message": "show me summary statistics"},
        params={"session_id": session_id},
    )
    print(f"Response: {response.json()['response']}")
    
    # Command 2: Clean data
    print("\n🧹 Request: 'clean this dataset'")
    response = requests.post(
        f"{API_URL}/chat",
        json={"message": "clean this dataset"},
        params={"session_id": session_id},
    )
    result = response.json()
    print(f"Response: {result['response']}")
    
    # Command 3: Generate synthetic data
    print("\n🤖 Request: 'generate 5 synthetic rows'")
    response = requests.post(
        f"{API_URL}/chat",
        json={"message": "generate 5 synthetic rows"},
        params={"session_id": session_id},
    )
    result = response.json()
    print(f"Response: {result['response']}")
    
    # Command 4: Export data
    print("\n💾 Request: 'save as parquet'")
    response = requests.post(
        f"{API_URL}/chat",
        json={"message": "save as parquet"},
        params={"session_id": session_id},
    )
    result = response.json()
    print(f"Response: {result['response']}")
    if "file_path" in result:
        print(f"File saved at: {result['file_path']}")
    
    # 5. Get operation history
    print("\n📜 Getting operation history...")
    response = requests.get(
        f"{API_URL}/operations",
        params={"session_id": session_id},
    )
    operations = response.json()
    print(f"Total operations: {operations['total']}")
    for op in operations["operations"][:3]:
        print(f"  - {op['type']}: {op['command'][:50]}...")
    
    # 6. List datasets
    print("\n📁 Listing datasets...")
    response = requests.get(
        f"{API_URL}/datasets",
        params={"session_id": session_id},
    )
    datasets = response.json()
    for ds in datasets["datasets"]:
        print(f"  - {ds['name']}: {ds['rows']} rows, {ds['columns']} columns")
    
    print("\n✅ Demo complete!")
    print(f"\n💡 Session ID for further use: {session_id}")


if __name__ == "__main__":
    print("=" * 50)
    print("   Syno AI - Quick Start Example")
    print("=" * 50)
    
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to Syno AI server.")
        print("   Make sure the server is running: python -m uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {e}")
