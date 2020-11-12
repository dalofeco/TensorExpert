"""
crypto_helper.py by Dalofeco

The CryptoInfluxDBHelper class provides a helper class for accessing data stored
within the CryptoPrices InfluxDB instance. Contains helpers for accessing Crypto data.


"""

import time
import datetime
import dateutil.parser
import numpy as np
import logging

from typing import Generator

from data.influxdb.helper import InfluxDBHelper
from constants.exceptions import (
    InvalidMetricException,
)
from model.twitter import TweetMapping


# Database helper class for accessing data stored in an exchange's
# database, providing convenient read-only functions
class TwitterInfluxDBHelper(InfluxDBHelper):
    # Constructor class for instantiating an CryptoInfluxDBHelper
    # Creates a client to connect to the InfluxDB and saves all
    # currency pairs supplied by parameter

    # Define expected keys for each entry as a class variable
    _EXPECTED_METRICS = [
        "id",
        "user_id",
        "username",
        "user_name",
        "user_followers",
        "user_following",
        "user_tweets",
        "text",
        "created_at",
    ]

    _DB_NAME = "TWITTER"

    # Constructor for creating an instance
    # Initializes a connection to the InfluxDB server
    #
    def __init__(self):

        # Define a logger
        self.logger = logging.getLogger(f"{__name__}")

        # Initialize helper with db name
        super().__init__(self._DB_NAME)

    #
    # Iterates through all entries for given currency pair
    #
    async def get_all(self) -> Generator[np.array, None, None]:

        # Define the metrics query
        metrics = list(TweetMapping.keys())
        metrics_query = ",".join(metrics)

        # Construct the query
        query = f"SELECT {metrics_query} FROM tweets"

        # Queue the query and wait for result
        result = await self.query(query)

        # Get all points generator
        all_points = result.get_points()

        # Return new generator with numpy array points
        for point in all_points:
            tweet = {}
            for key in TweetMapping.keys():
                tweet[key] = TweetMapping[key](point(key))

    #
    # Iterates through all entries for given currency pair and time range
    #
    async def get_all_in_range(
        self, currency_pair: str, start_time: float, end_time: float
    ) -> Generator[np.array, None, None]:

        # Define the metrics query
        metrics = ["price", "volume_24h", "best_ask", "best_bid"]
        metrics_query = ",".join(metrics)

        # Construct the query
        query = (
            "SELECT {0} FROM ticker WHERE currency_pair='{1}' "
            "AND time >= {2} AND time <= {3}".format(
                metrics_query,
                currency_pair.replace("-", "_"),
                int(start_time) * 10 ** 9,  # convert to ns for influxdb
                int(end_time) * 10 ** 9,  # convert to ns for influxdb
            )
        )

        # Queue the query and wait for result
        result = await self.query(query)

        # Get all points generator
        all_points = result.get_points()

        # Return new generator with numpy array points
        for point in all_points:
            yield np.array(
                [
                    [
                        dateutil.parser.isoparse(point["time"]).timestamp(),
                        float(point["price"]),
                        float(point["best_ask"]),
                        float(point["best_bid"]),
                        float(point["volume_24h"]),
                    ]
                ],
                dtype="f",
                ndmin=2,
            )
