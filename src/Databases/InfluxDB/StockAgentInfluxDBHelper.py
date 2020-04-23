"""

StockAgentInfluxDBHelper.py by Dalofeco

The StockAgentInfluxDBHelper class provides base functionality data access stored
within the InfluxDB instance.

"""

from Constants.StockProviders import Providers
from Databases.InfluxDB.InfluxDBHelper import InfluxDBHelper
from utils import Safe
import logging

from typing import List

# Database helper class for handling the Agent via using the StockTicker
# database and information, providing convenient update and read functions


class StockAgentInfluxDBHelper(InfluxDBHelper):

    # Define provider name (db name) as private class variable
    _PROVIDER = None

    # Define expected keys for each entry as a class variable
    _EXPECTED_ENTRY_KEYS = ['price', 'best_bid', 'best_ask', 'best_bid_size',
                            'best_ask_size', 'volume_24h', 'market_percent', 'time']

    # Constructor for creating an instance of StockTickerInfluxDBHelper
    # Initializes a connection to the MongoDB server
    #
    # PAREMETERS:
    #   exchange: <string> - defines exchange for data
    #   currencyPairs: <[]> - array of string constants defined in Databases.CurrencyPairs
    #
    def __init__(self, provider: str, symbols: List[str]):

        # Define a LOGGER
        self.logger = logging.getLogger(
            "StockAgentInfluxDBHelper-{}".format(provider[:4]))

        # Check exchange is supported
        if provider not in Providers.keys():
            # Log error and raise exception
            self.logger.warning("Provider not supported")
            raise Exception("Provider not supported")

        # Save exchange as class instance variable
        self._PROVIDER = provider

        # Initialize empty class symbols
        self.symbols = []

        # Check all currency pairs
        for symbol in symbols:

            # Make sure currency pair is supported by exchange
            if symbol in Providers[provider]['symbols']:
                # Append to currency pairs to pay attention to
                self.symbols.append(symbol)

        # Make sure at least one currency pair is added
        if len(self.symbols) == 0:
            raise Exception(
                "No acceptable symbols found for StockAgentInfluxDBHelper")

        # Superclass initializer connects database
        super().__init__(provider)

    # Adds a price entry to the database
    #
    async def add_price_entry(self, entry, symbol):

        # Initialize success to false
        success = False

        # Make sure currency pair supported
        if symbol not in self.symbols:
            # Log and raise exception w/error msg
            err_msg = f"{str(symbol)} not supported by StockAgentInfluxDBHelper"
            self.logger.error(err_msg)
            raise Exception(err_msg)

        # Make sure all expected values are supplied in entry
        if not (Safe.keysInDict(entry, self._EXPECTED_ENTRY_KEYS)):
            # Log and raise exception w/error msg
            err_msg = f"{str(symbol)} entry does not have all necessary keys."
            self.logger.error(err_msg)
            raise Exception(err_msg)

        # Get the time for the entry
        entry_time = entry['time']

        entry_values = {
            'price': float(entry['price']),
            'best_bid': float(entry['best_bid']),
            'best_ask': float(entry['best_ask']),
            'best_bid_size': float(entry['best_bid_size']),
            'best_ask_size': float(entry['best_ask_size']),
            'volume_24h': float(entry['volume_24h']),
            'market_percent': float(entry['market_percent'])
        }

        # Define the tags for the specific entry
        entry_tags = {'symbol': symbol}

        # Create the json entry with values, tags, and time
        entry = self.create_entry_json(
            "ticker", entry_values, entry_tags, entry_time)

        # Write data entry to influx db
        await self.add_entry([entry])

        return success
