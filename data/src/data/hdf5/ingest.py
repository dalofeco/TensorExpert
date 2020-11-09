import h5py
import logging
from datetime import datetime
from os import path

from typing import List
from typing import Union

from config.env import path_config
from model.crypto import CryptoTickMapping

# Get module logger
logger = logging.getLogger(__name__)


def _timestamp_to_filename(name: str, timestamp: float) -> str:
    try:
        dt = datetime.fromtimestamp(timestamp)
        return dt.strftime(f"{name}%Y-%m")

    except Exception as e:
        logger.error(f"Could not generate filename from timestamp: {e}")


def add_price_entries(exchange: str, currency_pair: str, ticks: List[dict]):
    filename: str = f"{exchange}-{currency_pair}.hdf5"
    filepath: str = path.join(path_config.h5py_data, filename)

    # Get reference to h5py file
    with h5py.File(filepath, "w") as h5py_file:

        # Get reference to ticker dataset
        ticker_h5py = h5py_file.get("ticker")

        # Make sure exists, otherwise create
        if not ticker_h5py:

            # Create ticker dataset
            ticker_h5py = h5py_file.create_dataset(
                "ticker",
                data=ticks,
                compression="gzip",
                dtype="f",
                chunks=True,
                maxshape=(5, None),
            )

        else:
            # Resize h5py dataset
            ticker_h5py.resize(ticker_h5py.shape[0] + len(ticks), axis=0)
            ticker_h5py[-len(ticks) :] = ticks
