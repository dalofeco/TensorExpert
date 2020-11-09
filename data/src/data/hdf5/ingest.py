from datetime import datetime
import numpy as np
import h5py
import logging

from typing import List
from typing import Union

from model.crypto import CryptoTickMapping

# Get module logger
logger = logging.getLogger(__name__)


def add_price_entries(filepath: str, ticks: np.array):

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
                maxshape=(None, 5),
            )

        else:
            # Resize h5py dataset
            ticker_h5py.resize(ticker_h5py.shape[0] + len(ticks), axis=0)
            ticker_h5py[-len(ticks) :] = ticks
