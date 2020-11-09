from data.hdf5.dataset import resolve_hdf5_filename
from data.hdf5.dataset import generate_hdf5_filename

import h5py

import logging

# Define module logger
logger = logging.getLogger(__name__)


def sample_pipeline(name: str, exchange: str, currency_pair: str):
    # Get path for hdf5 dataset
    filepath = resolve_hdf5_filename(
        generate_hdf5_filename(name, exchange, currency_pair)
    )

    # Open
    with h5py.File(filepath, "r") as database:
        sample_set = database["ticker"][0:10]

        i = 0
        for sample_tick in sample_set:
            i += 1
            logger.info("Structure --- Time | Price | Best Ask | Best Bid | Volume 24h")
            logger.info(f"Tick {i}/10 ({sample_tick.shape}) - {sample_tick}")