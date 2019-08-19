'''
CryptoMongoHelper.py by Dalofeco

The CryptoMongoHelper class provides a helper class for accessing data stored
within the CryptoPrices MongoDB instance. Contains helpers for accessing Crypto data.


'''

import time
import datetime

from Constants.Exceptions import InvalidMetricException, InvalidCurrencyPairException, InvalidExchangeException
from Constants.Exchanges import Exchanges
from Databases.InfluxDB.InfluxDBHelper import InfluxDBHelper
import logging


# Database helper class for accessing data stored in an exchange's
# database, providing convenient read-only functions
class CryptoInfluxDBHelper(InfluxDBHelper):
    # Constructor class for instantiating an CryptoInfluxDBHelper
    # Creates a client to connect to the InfluxDB and saves all
    # currency pairs supplied by parameter

    # Define expected keys for each entry as a class variable
    _EXPECTED_METRICS = ['price', 'best_bid', 'best_ask', 'volume_24h']

    # Constructor for creating an instance of CryptoTickerMongoHelper
    # Initializes a connection to the MongoDB server
    #
    def __init__(self, exchange):

        # Define a LOGGER
        self.logger = logging.getLogger(exchange + "-CryptoInfluxDBHelper")

        # Make sure supplied exchange is supported
        if exchange not in Exchanges.keys():
            raise InvalidExchangeException("Exchange not supported")

        # Initialize helper with exchange as db name
        super().__init__(exchange)

    #
    # Gets currency pairs for connected database
    #
    def get_currency_pairs(self):
        result = self.client.query("SHOW TAG VALUES WITH KEY=\"currency_pair\"")
        points = list(result.get_points())
        currency_pairs = list(map(lambda cp: cp['value'], points))
        return currency_pairs

    #
    # Gets prices for the defined interval in seconds provided
    # as a parameter for the currency pairs supplied
    #
    # PARAMETERS:
    #   metric:         <string>                - defines the metric to return (price, volume_24h, ...)
    #   currency_pair:  <string>                - contains currency pair constant defined in Databases.CurrencyPairs
    #   time_interval:  (<number>, <number>)    - start_time, end_time in unix time for prices
    #   aggregation:    (<number>)              - measurement aggregation in seconds
    #
    # RETURNS:
    #   prices - [ { price: <float>, time: <float> } ]
    #
    async def get_interval_values(self, metric, currency_pair, time_interval, aggregation=60):

        # Make sure metric is valid
        if metric not in self._EXPECTED_METRICS:
            raise InvalidMetricException("Metric {} is not supported!".format(metric))

        # Make sure a currency pair with specified the name is available
        if currency_pair not in self.get_currency_pairs():
            raise InvalidCurrencyPairException("Currency pair {} is not available at the exchange!")

        # Get start and end time in ns
        start_time = int(time_interval[0]) * (10**9)
        end_time = int(time_interval[1]) * (10**9)

        # Construct the query
        query = "SELECT mean(\"{0}\") FROM ticker WHERE currency_pair='{1}' " \
                "AND time >= {2} AND time <= {3} GROUP BY time({4}s)" \
            .format(metric, currency_pair, start_time, end_time, aggregation)

        # Queue the query and wait for result
        result = await self.query(query)
        values = list(result.get_points())

        return values
    #
    # # Returns an array of the last price for the specified
    # # currencies provided as a parameter
    # #
    # # PARAMETERS:
    # #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    # # RETURNS:
    # #   prices: {<currencyPair> : { <entry_data } }
    # #
    # async def getLastPrice(self, currencyPairs):
    #
    #     # Initialize empty prices dict
    #     prices = {}
    #
    #     # Fetch the last price using built-in function
    #     lastPrices = await self.getLastNHoursPrices(currencyPairs, 1)
    #
    #     # Convert the dict of arrays into a dict of a single dict by iterating
    #     for currencyPair, data in lastPrices.items():
    #         # Only one data entry, get first one
    #         prices[currencyPair] = {
    #             'currencyPair': currencyPair,
    #             'price': float(data[0]['price']),
    #             'time': data[0]['time'],
    #             'exchange': data[0]['exchange'],
    #             'low_24h': float(data[0]['low_24h']),
    #             'high_24h': float(data[0]['high_24h']),
    #             'volume_24h': float(data[0]['volume_24h'])
    #         }
    #
    #     return prices
    #
    # # Gets the last N price updates for each currencyPair
    # # by querying the database and skipping the rest
    # #
    # # PARAMETERS:
    # #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    # #   N: integer defining the last number of prices to fetch
    # # RETURNS:
    # #   prices - { <currencyPair> : { <entry_data> } }
    # #
    # async def getLastNHoursPrices(self, currencyPairs, N):
    #
    #     # Initialize empty prices dictionary
    #     prices = {}
    #
    #     # Performance metrics
    #     startTime = time.time()
    #
    #     # Get all names for collections (equal to currency pair names)
    #     collectionNames = self.db.list_collection_names()
    #
    #     # Iterate through all supplied currency pairs
    #     for currencyPair in currencyPairs:
    #
    #         # Make sure currency pair is present in collections
    #         if currencyPair in collectionNames:
    #
    #             # Get collection for currency pair
    #             collection = self.db[currencyPair]
    #
    #             pricesList = []
    #
    #             # Get last N prices on MotorCursor
    #             async for priceEntry in collection.find().skip(collection.count() - N):
    #                 # Get element and remove mongo id
    #                 element = priceEntry
    #                 del element["_id"]
    #
    #                 # Add to prices list
    #                 pricesList.append(element)
    #
    #             # And add to prices object
    #             prices[currencyPair] = pricesList
    #
    #     # Performance metrics logging
    #     self.LOGGER.log("Got last {0} prices for {1} currencies in {2} seconds.".format(N, len(currencyPairs),
    #                                                                                     time.time() - startTime))
    #
    #     return prices
