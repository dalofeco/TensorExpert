"""

CryptoAgentInfluxDBHelper.py by Dalofeco

The CryptoAgentInfluxDBHelper class provides base functionality data access stored
within the InfluxDB instance.

"""

from Constants.Exchanges import Exchanges
from Databases.InfluxDB.InfluxDBHelper import InfluxDBHelper
from utils import Safe
import logging


# Database helper class for handling the Agent via using the CryptoTicker
# database and information, providing convenient update and read functions
class CryptoAgentInfluxDBHelper(InfluxDBHelper):
    # Constructor class for instantiating a CryptoTickerMongoHelper
    # Creates a client to connect to the MongoDB and saves all
    # currency pairs supplied by parameter
    #
    # PARAMETERS:
    #   currencyPairs: array of CurrencyPairs string constants from Exchanges.CurrencyPairs
    #

    # Define exchange name (db name) as class variable
    _EXCHANGE = None

    # Define expected keys for each entry as a class variable
    _EXPECTED_ENTRY_KEYS = ['price', 'best_bid', 'best_ask', 'volume_24h', 'time']

    # Constructor for creating an instance of CryptoTickerMongoHelper
    # Initializes a connection to the MongoDB server
    #
    # PAREMETERS:
    #   exchange: <string> - defines exchange for data
    #   currencyPairs: <[]> - array of string constants defined in Databases.CurrencyPairs
    #
    def __init__(self, exchange, currency_pairs):

        # Superclass initializer
        super().__init__()

        # Define a LOGGER
        self.logger = logging.getLogger("CryptoAgentInfluxDBHelper-{}".format(exchange[:4]))

        # Initialize empty class currency pairs
        self.currency_pairs = []

        # Check exchange is supported
        if exchange not in Exchanges.keys():
            # Log error and raise exception
            self.logger.warning("Exchange not supported")
            raise Exception("Exchange not supported")

        # Save exchange as class instance variable
        self._EXCHANGE = exchange

        # Check all currency pairs
        for currency_pair in currency_pairs:

            # Make sure currency pair is supported by exchange
            if currency_pair in Exchanges[exchange]['currencyPairs']:
                # Append to currency pairs to pay attention to
                self.currency_pairs.append(currency_pair)

        # Make sure at least one currency pair is added
        if len(self.currency_pairs) == 0:
            raise Exception("No acceptable currency pairs found for CryptoAgentInfluxDBHelper")

        # Connect to database, no collection
        self.connect(exchange)

    # Adds a price entry to the database
    #
    async def add_price_entry(self, entry, currency_pair):

        # Initialize success to false
        success = False

        # Make sure currency pair supported
        if currency_pair not in self.currency_pairs:
            # Log and raise exception w/error msg
            err_msg = str(currency_pair) + " not supported by CryptoAgentInfluxDBHelper"
            self.logger.error(err_msg)
            raise Exception(err_msg)

        # Make sure all expected values are supplied in entry
        if not (Safe.keysInDict(entry, self._EXPECTED_ENTRY_KEYS)):
            # Log and raise exception w/error msg
            err_msg = str(currency_pair) + " entry does not have all necessary keys."
            self.logger.error(err_msg)
            raise Exception(err_msg)

        # Get the time for the entry
        entry_time = entry['time']

        currency_pair_underscore = currency_pair.replace("-", "_")

        # Create entries for different measurements
        price_entry = self.create_entry_json("price", float(entry['price']),
                                             {'currency_pair': currency_pair_underscore}, entry_time)
        best_bid_entry = self.create_entry_json("best_bid", float(entry['best_bid']),
                                                {'currency_pair': currency_pair_underscore}, entry_time)
        best_ask_entry = self.create_entry_json("best_ask", float(entry["best_ask"]),
                                                {'currency_pair': currency_pair_underscore}, entry_time)
        vol_24hr_entry = self.create_entry_json("volume_24h", float(entry["volume_24h"]),
                                                {'currency_pair': currency_pair_underscore}, entry_time)

        # Write data points to influx db
        self.client.write_points([price_entry, best_ask_entry, best_bid_entry, vol_24hr_entry])

        return success
