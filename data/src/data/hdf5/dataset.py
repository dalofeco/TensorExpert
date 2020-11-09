import numpy as np
import h5py
import logging
from os import path

from config.env import path_config

from data.influxdb.crypto import CryptoInfluxDBHelper
from data.hdf5.ingest import append_price_entries
from model.crypto import CryptoTick

from typing import AsyncGenerator
from typing import Union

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
    return f"{name.lower()}-{exchange.lower()}-{currency_pair.lower()}.hdf5"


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
    ingestion_batch_size: int = 500

    # Keep track of total entries
    total_entries: int = 0

    # Get reference to h5py file
    with h5py.File(filepath, "w-") as h5py_file:

        # Create batch generator function from one-at-a-time data generator
        batch_generator = _batch_generator(data_generator, ingestion_batch_size)
        first_batch = await batch_generator.__anext__()

        # Create dataset with first batch of data
        ticker_dataset = h5py_file.create_dataset(
            "ticker",
            data=first_batch,
            compression="gzip",
            dtype="f",
            chunks=True,
            maxshape=(None, 5),
        )
        total_entries += len(first_batch)

        # Iterate via generator to add additional batches
        async for data_batch in batch_generator:
            append_price_entries(ticker_dataset, data_batch)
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
    from_timestamp: Union[float, None] = None,
    to_timestamp: Union[float, None] = None,
):

    # Define new crypto helper to fetch data
    helper = CryptoInfluxDBHelper(exchange)
    data_generator = None
    
    # Get within in time range if provided
    if from_timestamp is not None and to_timestamp is not None:
        data_generator = helper.get_all_in_range(
            currency_pair, from_timestamp, to_timestamp
        )

    # Get all entries otherwise
    else:
        data_generator = helper.get_all(currency_pair)

    # Call create dataset with data geneator from influxdb helper
    await create_dataset(name, exchange, currency_pair, data_generator)

    # Disconnect helper
    helper.disconnect()


# Append a dataset with a given data generator
async def append_dataset(
    name: str,
    exchange: str,
    currency_pair: str,
    data_generator: AsyncGenerator[np.array, None],
):
    logger.info(f"Appending {currency_pair} dataset {name} for {exchange}")

    # Generate filename from details
    filename = generate_hdf5_filename(name, exchange, currency_pair)

    # Get full file path
    filepath = resolve_hdf5_filename(filename)

    # Define ingestion batch size
    ingestion_batch_size: int = 500

    # Keep track of total entries
    total_entries: int = 0

    # Get reference to h5py file
    with h5py.File(filepath, "a") as h5py_file:

        # Get reference to ticker dataset
        ticker_dataset = h5py_file["ticker"]

        # Iterate via generator in batches of batch_size
        async for data_batch in _batch_generator(data_generator, ingestion_batch_size):
            append_price_entries(ticker_dataset, data_batch)
            total_entries += len(data_batch)

    # Log completion event
    logger.info(
        f"Successfully created {currency_pair} dataset {name} for {exchange} with {total_entries} points"
    )


# Append to a dataset from an influxdb data source
async def append_dataset_from_influxdb(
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
    await append_dataset(name, exchange, currency_pair, data_generator)

    # Disconnect helper
    helper.disconnect()
