from dotenv import load_dotenv
from pathlib import Path
import os

# Load dot env
load_dotenv(dotenv_path="../te.env")

# Get environment from env variable
environment: str = os.environ.get("PYTHONENV")


class env_config:
    environment: str = environment
    production: bool = environment == "production"
    development: bool = environment == "development"
    testing: bool = environment == "testing"
    version: str = "0.0.1"


class path_config:
    logs: Path = Path(os.environ.get("TE_LOGS"))
    data: Path = Path(os.environ.get("TE_DATA"))
    ndjson_data: Path = Path(os.environ.get("TE_DATA")) / "ndjson"
    hdf5_data: Path = Path(os.environ.get("TE_DATA")) / "hdf5"
