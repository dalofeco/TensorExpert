'''
CryptoMongoHelper.py by Dalofeco

The CryptoMongoHelper class provides a helper class for accessing data stored
within the CryptoPrices MongoDB instance. Contains helpers for accessing Crypto data.

March 2018
'''

import time
from pymongo import MongoClient
from Databases.Exchanges import Exchanges  
from Databases.MongoHelper import MongoHelper
from utils import Safe

# Database helper class for accessing data stored in the CryptoTicker
# database, providing convenient read-only functions
class CryptoMongoHelper(MongoHelper):
    
    # Constructor class for instantiating a CryptoTickerMongoHelper
    # Creates a client to connect to the MongoDB and saves all 
    # currency pairs supplied by parameter
    #
    # PARAMETERS:
    #   currencyPairs: array of CurrencyPairs string constants from Exchanges.CurrencyPairs
    #
    
    # Define db name as class variable 
    _TICKER_DB_NAME = "CryptoTickers"
    
    # Define expected keys for each entry as a class variable
    _EXPECTED_PRICE_KEYS = ['price', 'best_bid', 'exchange', 'time', 'best_ask', 'high_24h', 'currencyPair', 'volume_24h', 'low_24h']
    
    
    # Constructor for creating an instance of CryptoTickerMongoHelper
    # Initializes a connection to the MongoDB server 
    #
    def __init__(self):
        
        # Initialize all db and collection objects
        self.connectDatabase(self._TICKER_DB_NAME, None)
    
    # Gets the last N price updates for each currencyPair
    # by querying the database and skipping the rest
    # 
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    #   N: integer defining the last number of prices to fetch
    # RETURNS:
    #   prices - { <currencyPair> : { <entry_data> } }
    #
    def getLastNPrices(self, currencyPairs, N):
        
        # Initialize empty prices dictionary
        prices = {}
        
        # Performance metrics
        startTime = time.time()
        
        # Get all names for collections (equal to currency pair names)
        collectionNames = self.db.collection_names()
        
        # Iterate through all supplied currency pairs
        for currencyPair in currencyPairs:
            
            # Make sure currency pair is present in collections
            if (currencyPair in collectionNames):
                
                # Get collection for currency pair
                collection = self.db[currencyPair]
                
                # Get last N prices and add to prices object
                prices[currencyPair] = list(collection.find().skip(collection.count() - N))

                # For each element
                for element in prices[currencyPair] :
                    
                    # Remove mongo id before returing
                    del element["_id"]
                
        # Performance metrics logging
        print("Got last {0} prices for {1} currencies in {2} seconds.".format(N, len(currencyPairs), time.time()-startTime))
                
        return prices
                
    # Gets prices for the defined interval in seconds provided
    # as a parameter for the currency pairs supplied
    #
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    #   interval - (<number>, <number>): startTime, endTime in seconds for time for prices
    #
    # RETURNS:
    #   prices - { <currencyPair> : {<entry_data>} }
    #
    def getIntervalPrices(self, currencyPairs, interval):
        
        # Intialize empty prices dict
        prices = {}
        
        # Get existing collection names
        collectionNames = self.db.collection_names()
        
        # Get current time and subtract lookback seconds for start time
        endTime = interval[1]
        startTime = interval[0]
        
        # Iterate through each currency pair
        for currencyPair in currencyPairs:
            
            # Make sure a collection with the name exists
            if currencyPair in collectionNames:
        
                # Get the collection
                collection = self.db[currencyPair]
                
                # Return items in defined time range
                prices[currencyPair] = collection.find({"time": {'$gt': startTime, '$lt': endTime}})

        return prices
            
                          
    # Returns an array of the last price for the specified
    # currencies provided as a parameter
    #
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    # RETURNS:
    #   prices: {<currencyPair> : { <entry_data } }
    #
    def getLastPrice(self, currencyPairs):
        
        # Initialize empty prices dict
        prices = {}
        
        # Fetch the last price using built-in function
        lastPrices = self.getLastNPrices(currencyPairs, 1)
        
        # Convert the dict of arrays into a dict of a single dict by iterating
        for currencyPair, data in lastPrices.items():
            
            # Only one data entry, get first one
            prices[currencyPair] = {
                'currencyPair': currencyPair,
                'price': float(data[0]['price']),
                'time': data[0]['time'],
                'exchange': data[0]['exchange'],
                'low_24h': float(data[0]['low_24h']),
                'high_24h': float(data[0]['high_24h']),
                'volume_24h': float(data[0]['volume_24h'])
            }
        
        return prices
    
        