from config.env import env_config
from config.log import configure_logger
import sys
import asyncio

from data.hdf5.dataset import create_dataset_from_influxdb
from data.hdf5.pipeline import sample_pipeline
from agent.monitor import monitor_influxdb_agents

def print_usage_and_exit():
    print(
        " Usage: ./tensorexpert data <module>"
        "        ./tensorexpert data dataset create <name> <exchange> <currency> <start> <end>"
        "        ./tensorexpert data dataset create <name> <exchange> <currency> <start> <end>"
        "        ./tensorexpert data dataset sample <name> <exchange> <currency>"
        "        ./tensorexpert data dataset agent monitor"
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
        if len(sys.argv) != 6 and len(sys.argv) != 8:
            return print_usage_and_exit()

        # Notice auto selection of data source
        logger.debug("Automatically setting data source to InfluxDB")

        # Get rest of arguments
        name = sys.argv[3]
        exchange = sys.argv[4]
        currency_pair = sys.argv[5]

        # Get optional time args
        start_time = sys.argv[6] if len(sys.argv == 8) else None
        end_time = sys.argv[7] if len(sys.argv == 8) else None

        # Create the dataset
        asyncio.run(
            create_dataset_from_influxdb(
                name, exchange, currency_pair, start_time, end_time
            )
        )

    # Agent actions
    elif action == "agent":

        # Assert expected num of args
        if len(sys.argv != 4):
            return print_usage_and_exit()

        # Get args
        agent_action = sys.argv[3]

        # Monitor agents from influxdb
        if agent_action == "monitor":
            monitor_influxdb_agents()
            
        else:
            return print_usage_and_exit()
        
    # Sample a dataset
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
