import numpy as np
import logging
from os import path

from config.env import path_config

from data.influxdb.crypto import CryptoInfluxDBHelper
from data.hdf5.ingest import add_price_entries
from model.crypto import CryptoTick

from typing import AsyncGenerator

# Define module logger
logger = logging.getLogger(__name__)


async def _batch_generator(
    generator: AsyncGenerator[np.array, None], n: int = 1
) -> AsyncGenerator[np.array, None]:

    # Define a batch
    batch = None

    # Generate items and dispatch in batch
    async for item in generator:
        batch = (
            np.concatenate((batch, item), axis=0)
            if batch is not None
            else np.array(item, dtype="f", ndmin=2)
        )

        # Yield complete batches
        if batch.shape[0] > n:
            yield batch
            batch = None

    # Yield last incomplete batch
    if batch is not None and batch.shape[0] > n:
        yield batch
        batch = None


def generate_hdf5_filename(name: str, exchange: str, currency_pair: str) -> str:
    return f"{exchange.lower()}-{currency_pair.lower()}-{name.lower()}.hdf5"


def resolve_hdf5_filename(filename: str) -> str:
    return path.join(path_config.h5py_data, filename)


# Create a dataset from given data generator
async def create_dataset(
    name: str,
    exchange: str,
    currency_pair: str,
    data_generator: AsyncGenerator[np.array, None],
):
    logger.info(f"Creating {currency_pair} dataset {name} for {exchange}")

    # Generate filename from details
    filename = generate_hdf5_filename(name, exchange, currency_pair)

    # Get full file path
    filepath = resolve_hdf5_filename(filename)

    # Define ingestion batch size
    ingestion_batch_size: int = 50

    # Keep track of total entries
    total_entries: int = 0

    # Iterate via generator in batches of batch_size
    async for data_batch in _batch_generator(data_generator, ingestion_batch_size):
        add_price_entries(filepath, data_batch)
        total_entries += len(data_batch)

    # Log completion event
    logger.info(
        f"Successfully created {currency_pair} dataset {name} for {exchange} with {total_entries} points"
    )


# Create a dataset from an influxdb data source
async def create_dataset_from_influxdb(
    name: str,
    exchange: str,
    currency_pair: str,
    from_timestamp: float,
    to_timestamp: float,
):

    # Define new crypto helper to fetch data
    helper = CryptoInfluxDBHelper(exchange)
    data_generator = helper.get_all_in_range(
        currency_pair, from_timestamp, to_timestamp
    )

    # Call create dataset with data geneator from influxdb helper
    await create_dataset(name, exchange, currency_pair, data_generator)

    # Disconnect helper
    helper.disconnect()
