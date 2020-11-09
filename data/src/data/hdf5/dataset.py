import numpy as np
import logging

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
    batch = []

    # Generate items and dispatch in batch
    async for item in generator:
        batch.append(np.array(item).reshape(5, 1))
        if len(batch) > n:
            yield np.array(batch, dtype="f").reshape(5, len(batch))
            batch = []

    # Yield last incomplete batch
    if len(batch) > n:
        batch = np.array([], dtype="f")
        yield batch


# Create a dataset from given data generator
async def create_dataset(
    name: str,
    exchange: str,
    currency_pair: str,
    data_generator: AsyncGenerator[np.array, None],
):
    logger.info(f"Creating {currency_pair} dataset {name} for {exchange}")

    # Define ingestion batch size
    ingestion_batch_size: int = 50

    # Keep track of total entries
    total_entries: int = 0

    # Iterate via generator in batches of batch_size
    async for data_batch in _batch_generator(data_generator, ingestion_batch_size):
        add_price_entries(exchange, currency_pair, data_batch)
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
