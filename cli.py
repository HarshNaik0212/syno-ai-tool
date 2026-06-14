"""
Syno AI CLI - Command Line Interface

Usage:
    synoai upload data.csv --session SESSION_ID
    synoai chat "clean this dataset" --session SESSION_ID
    synoai profile --session SESSION_ID
    synoai generate --rows 1000 --session SESSION_ID
    synoai export --format parquet --session SESSION_ID
"""
import click
import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api/v1"


@click.group()
def cli():
    """Syno AI - Synthetic Data Generation Chatbot"""
    pass


@cli.command()
def create_session():
    """Create a new session."""
    try:
        response = requests.post(f"{API_URL}/session/create")
        data = response.json()
        click.echo(click.style("✅ Session created!", fg="green"))
        click.echo(f"Session ID: {click.style(data['session_id'], fg='yellow')}")
        click.echo(f"Created: {data['created_at']}")
    except Exception as e:
        click.echo(click.style(f"❌ Error: {e}", fg="red"))


@cli.command()
@click.argument("files", nargs=-1, type=click.Path(exists=True))
@click.option("--session", required=True, help="Session ID")
def upload(files, session):
    """Upload files to a session."""
    try:
        uploaded_files = []
        for file_path in files:
            with open(file_path, "rb") as f:
                files_dict = {"files": (Path(file_path).name, f)}
                response = requests.post(
                    f"{API_URL}/upload",
                    files=files_dict,
                    params={"session_id": session},
                )
                if response.status_code == 200:
                    uploaded_files.append(Path(file_path).name)
                    click.echo(click.style(f"✅ Uploaded: {file_path}", fg="green"))
                else:
                    click.echo(click.style(f"❌ Failed: {file_path}", fg="red"))
        
        if uploaded_files:
            click.echo(click.style(f"\n📁 Total uploaded: {len(uploaded_files)} file(s)", fg="blue"))
    except Exception as e:
        click.echo(click.style(f"❌ Error: {e}", fg="red"))


@cli.command()
@click.argument("message")
@click.option("--session", required=True, help="Session ID")
def chat(message, session):
    """Send a chat command."""
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={"message": message},
            params={"session_id": session},
        )
        data = response.json()
        
        click.echo("\n" + "=" * 50)
        click.echo(click.style("🤖 Syno AI Response", fg="cyan", bold=True))
        click.echo("=" * 50)
        click.echo(data.get("response", "No response"))
        
        if "stats" in data:
            click.echo("\n📊 Statistics:")
            for key, value in data["stats"].items():
                click.echo(f"  • {key}: {value}")
        
        if "summary" in data:
            click.echo("\n📋 Summary:")
            for key, value in data["summary"].items():
                click.echo(f"  • {key}: {value}")
        
        click.echo("=" * 50 + "\n")
        
    except Exception as e:
        click.echo(click.style(f"❌ Error: {e}", fg="red"))


@cli.command()
@click.option("--session", required=True, help="Session ID")
def profile(session):
    """Get data profile."""
    try:
        response = requests.get(
            f"{API_URL}/profile",
            params={"session_id": session},
        )
        data = response.json()
        
        if "profile" in data:
            profile = data["profile"]
            
            click.echo("\n" + "=" * 50)
            click.echo(click.style("📊 Data Profile", fg="cyan", bold=True))
            click.echo("=" * 50)
            
            overview = profile.get("overview", {})
            click.echo(f"\n📁 Overview:")
            click.echo(f"  • Rows: {overview.get('total_rows', 'N/A')}")
            click.echo(f"  • Columns: {overview.get('total_columns', 'N/A')}")
            click.echo(f"  • Memory: {overview.get('memory_usage_mb', 0):.2f} MB")
            
            quality = profile.get("data_quality", {})
            click.echo(f"\n⭐ Quality Score: {quality.get('overall_score', 'N/A')} ({quality.get('grade', 'N/A')})")
            
            click.echo("\n" + "=" * 50 + "\n")
        
    except Exception as e:
        click.echo(click.style(f"❌ Error: {e}", fg="red"))


@cli.command()
@click.option("--session", required=True, help="Session ID")
@click.option("--rows", default=1000, help="Number of rows to generate")
@click.option("--model", default="ctgan", type=click.Choice(["ctgan", "tvae", "gaussian"]))
def generate(session, rows, model):
    """Generate synthetic data."""
    message = f"generate {rows} synthetic rows using {model}"
    
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={"message": message},
            params={"session_id": session},
        )
        data = response.json()
        
        click.echo(click.style(f"\n✅ {data.get('response', 'Generated')}", fg="green"))
        
        if "model_info" in data:
            click.echo("\n🤖 Model Info:")
            for key, value in data["model_info"].items():
                click.echo(f"  • {key}: {value}")
        
    except Exception as e:
        click.echo(click.style(f"❌ Error: {e}", fg="red"))


@cli.command()
@click.option("--session", required=True, help="Session ID")
@click.option("--format", default="csv", type=click.Choice(["csv", "parquet", "excel", "json"]))
@click.option("--destination", default="local", type=click.Choice(["local", "s3", "gcs"]))
def export(session, format, destination):
    """Export data."""
    try:
        response = requests.post(
            f"{API_URL}/export",
            json={"format": format, "destination": destination},
            params={"session_id": session},
        )
        data = response.json()
        
        click.echo(click.style(f"\n✅ Exported as {format} to {destination}", fg="green"))
        
        if "file_path" in data:
            click.echo(f"📁 File: {data['file_path']}")
        if "s3_path" in data:
            click.echo(f"☁️ S3: {data['s3_path']}")
        if "gcs_path" in data:
            click.echo(f"☁️ GCS: {data['gcs_path']}")
        
    except Exception as e:
        click.echo(click.style(f"❌ Error: {e}", fg="red"))


@cli.command()
@click.option("--session", required=True, help="Session ID")
def undo(session):
    """Undo last operation."""
    try:
        response = requests.post(
            f"{API_URL}/undo",
            params={"session_id": session},
        )
        data = response.json()
        click.echo(click.style(f"\n✅ {data.get('message', 'Undone')}", fg="green"))
    except Exception as e:
        click.echo(click.style(f"❌ Error: {e}", fg="red"))


@cli.command()
@click.option("--session", required=True, help="Session ID")
def datasets(session):
    """List all datasets in session."""
    try:
        response = requests.get(
            f"{API_URL}/datasets",
            params={"session_id": session},
        )
        data = response.json()
        
        click.echo("\n" + "=" * 50)
        click.echo(click.style("📁 Datasets", fg="cyan", bold=True))
        click.echo("=" * 50)
        
        for ds in data["datasets"]:
            synthetic = "🤖" if ds.get("is_synthetic") else "📊"
            click.echo(f"\n{synthetic} {ds['name']}")
            click.echo(f"  • Rows: {ds['rows']:,} | Columns: {ds['columns']}")
            click.echo(f"  • Format: {ds['format']} | Created: {ds['created_at']}")
        
        click.echo(f"\nCurrent: {data.get('current_dataset', 'None')}")
        click.echo("=" * 50 + "\n")
        
    except Exception as e:
        click.echo(click.style(f"❌ Error: {e}", fg="red"))


if __name__ == "__main__":
    cli()
