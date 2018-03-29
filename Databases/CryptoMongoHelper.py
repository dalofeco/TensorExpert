'''
CryptoMongoHelper.py by Dalofeco

The CryptoMongoHelper class provides a helper class for accessing data stored
within the CryptoPrices MongoDB instance. Contains helpers for accessing Crypto data.

March 2018
'''

import time, sys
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
    # PAREMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    #
    def __init__(self, currencyPairs):
        
        # Initialize empty currency pairs
        self.currencyPairs = []

        # Check all exchanges
        for exchange in Exchanges:
            
            # Check all currency pairs
            for currencyPair in currencyPairs:
            
                # Make sure currency pair is supported by exchange
                if (currencyPair in Exchanges[exchange]['currencyPairs']):
                    
                    # Make sure not adding duplicate to currency pairs
                    if not (currencyPair in self.currencyPairs):
                        self.currencyPairs.append(currencyPair)
        
        # Make sure at least one currency pair is added 
        if (len(self.currencyPairs) == 0):
            raise Exception("No acceptable currency pairs found for CryptoTickerMongoHelper")
        
        # Initialize MongoClient
        self._client = MongoClient(self.MONGO_HOST, self.MONGO_PORT)

        # Get the database from mongo
        self._db = self._client[self._TICKER_DB_NAME];
                                  
    
    # Gets the last N price updates for each currencyPair
    # by querying the database and skipping the rest
    # 
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    #   N: integer defining the last number of prices to fetch
    #
    def getLastNPrices(self, currencyPairs, N):
        
        # Initialize empty prices dictionary
        prices = {}
        
        # Performance metrics
        startTime = time.time()
        
        # Get all names for collections (equal to currency pair names)
        collectionNames = self._db.collection_names()
        
        # Iterate through all supplied currency pairs
        for currencyPair in currencyPairs:
            
            # Make sure currency pair is present in collections
            if (currencyPair in collectionNames):
                
                # Get collection for currency pair
                collection = self._db[currencyPair]
                
                # Get last N prices and add to prices object
                prices[currencyPair] = list(collection.find().skip(collection.count() - N))

                # For each element
                for element in prices[currencyPair] :
                    
                    # Remove mongo id before returing
                    del element["_id"]
                
        # Performance metrics logging
        print("Got last {0} prices for {1} currencies in {2} seconds.".format(N, len(currencyPairs), time.time()-startTime))
                
        return prices
                
    # Gets prices for the last number seconds provided
    # as a parameter for the currency pairs supplied
    #
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    #   seconds: integer defining the number of seconds to look back in time for prices
    #
    def getLastSecondsPrices(self, currencyPairs, seconds):
        
        # Intialize empty prices dict
        prices = {}
        
        # Get existing collection names
        collectionNames = self._db.collection_names()
        
        # Get current time and subtract lookback seconds for start time
        currentTime = time.time()
        startTime = currentTime-seconds
        
        # Iterate through each currency pair
        for currencyPair in currencyPairs:
            
            # Make sure a collection with the name exists
            if currencyPair in collectionNames:
        
                # Get the collection
                collection = self._db[currencyPair]
                
                # Return items in defined time range
                prices[currencyPair] = collection.find({"time": {'$gt': startTime, '$lt': currentTime}})

        # Performance metrics logging
        print("Got prices for {0} currencies in the last {1} seconds in {2} seconds.".format(len(currencyPairs), seconds, time.time()-startTime))
        
        return prices
            
                          
    # Returns an array of the last price for the specified
    # currencies provided as a parameter
    #
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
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
    
        