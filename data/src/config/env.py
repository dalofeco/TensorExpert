import os

# Get environment from env variable
environment: str = os.environ.get("PYTHON_ENV")


class env_config:
    production: bool = environment == "production"
    development: bool = environment == "development"
    testing: bool = environment == "testing"
    version: str = "0.0.1"


class path_config:
    logs: str = os.path.join(os.getcwd(), "../logs")
    h5py_data: str = os.path.join(os.getcwd(), "../h5py")
