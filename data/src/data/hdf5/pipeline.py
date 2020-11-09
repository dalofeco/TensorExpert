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
        ticker_dataset = database["ticker"]
        total_ticks = ticker_dataset.shape[0]
        sample_set = database["ticker"][0:1000]

        logger.info(f"{name} {exchange} {currency_pair} dataset")
        logger.info(f"\t Shape={ticker_dataset.shape}")
        logger.info("Tick\t\tTime\t\t\tPrice\t\tBest Ask\t"
                    "Best Bid\t\tVolume 24h")

        i = 0
        for sample_tick in sample_set:
            i += 1
            logger.info(
                f"Tick {i}/{total_ticks}\t{sample_tick[0]:8.0f}\t\t"
                f"{sample_tick[1]:8.2f}\t{sample_tick[2]:8.2f}\t"
                f"{sample_tick[3]:8.2f}\t{sample_tick[4]:8.2f}"
            )
