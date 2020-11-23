import os

# Get environment from env variable
environment: str = os.environ.get("PYTHONENV")


class env_config:
    environment: str = environment
    production: bool = environment == "production"
    development: bool = environment == "development"
    testing: bool = environment == "testing"
    version: str = "0.0.1"


class path_config:
    logs: str = os.environ.get("TE_LOGS")
    data: str = os.environ.get("TE_DATA")
    ndjson_data: str = os.path.join(os.environ.get("TE_DATA"), "ndjson")
    hdf5_data: str = os.path.join(os.environ.get("TE_DATA"), "hdf5")
