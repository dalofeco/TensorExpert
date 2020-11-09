from datetime import datetime
import numpy as np
import h5py
import logging

from typing import List
from typing import Union

from model.crypto import CryptoTickMapping

# Get module logger
logger = logging.getLogger(__name__)


def append_price_entries(dataset: h5py.Dataset, ticks: np.array, mode: str = "w"):

    # Resize h5py dataset
    dataset.resize(dataset.shape[0] + len(ticks), axis=0)
    dataset[-len(ticks) :] = ticks
