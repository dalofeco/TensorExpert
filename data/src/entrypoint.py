from config.env import env_config
from config.log import configure_logger
import sys
import asyncio

from data.hdf5.dataset import create_dataset
from data.hdf5.dataset import create_dataset_from_influxdb
from data.hdf5.pipeline import sample_pipeline


def print_usage_and_exit():
    print("Usage: ./tensorexpert data <module>")
    print(
        "       ./tensorexpert data dataset create <name> <exchange> <currency> <start> <end>"
    )
    exit(1)


# Define modules executable from entrypoint
def version():
    print(f"tensorexpert-data version {env_config.version}")
    exit(0)


def dataset():
    # Get action from argument
    action = sys.argv[2]

    # Create dataset action
    if action == "create":

        # Assert expected num of arguments
        if len(sys.argv) != 8:
            return print_usage_and_exit()

        # Notice auto selection of data source
        logger.info("Automatically setting data source to InfluxDB")

        # Get rest of arguments
        name = sys.argv[3]
        exchange = sys.argv[4]
        currency_pair = sys.argv[5]
        start_time = sys.argv[6]
        end_time = sys.argv[7]

        # Create the dataset
        asyncio.run(
            create_dataset_from_influxdb(
                name, exchange, currency_pair, start_time, end_time
            )
        )

    elif action == "sample":

        # Assert expected num of arguments
        if len(sys.argv) != 6:
            return print_usage_and_exit()

        # Get rest of arguments
        name = sys.argv[3]
        exchange = sys.argv[4]
        currency_pair = sys.argv[5]

        # Sample the pipeline
        sample_pipeline(name, exchange, currency_pair)


if __name__ == "__main__":
    logger = configure_logger()

    logger.info(f"TensorExpert Data v{env_config.version}")

    # Expect at least one argument
    if len(sys.argv) < 2:
        print_usage_and_exit()

    # Get expected argument
    module = sys.argv[1]

    # Version checker
    if module == "version":
        version()

    # Dataset module
    elif module == "dataset":
        dataset()

    else:
        print_usage_and_exit()
