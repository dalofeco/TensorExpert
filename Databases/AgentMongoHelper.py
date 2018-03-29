'''
MongoHelper.py by Dalofeco

The MongoHelper class provides helper classes for accessing data stored
within the MongoDB instance. Contains Auth and CryptoTicker helpers, for
managing authentication and price ticker data respectively.

March 2018
'''

import time, sys
from pymongo import MongoClient
from Databases.Exchanges import Exchanges  
from Databases.MongoHelper import MongoHelper
from utils import Safe

# Database helper class for handling the Agent via using the CryptoTicker
# database and information, providing convenient update and read functions
class AgentMongoHelper(MongoHelper):
    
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
                                  
    
        
    # Adds a new price entry to the CryptoTicker collection. Entry 
    # provides the data and includes the currency pair for which
    # the new price is to be added.
    #
    # PARAMETERS:
    #   entry: {} dict object with entry keys
    #
    def addPriceEntry(self, entry):
     
        # Make sure expected price keys are present
        if Safe.keysInDict(entry, self._EXPECTED_PRICE_KEYS):
    
            # Get currency pair
            currencyPair = entry['currencyPair']

            # Entry in correct collection
            self._db[currencyPair].insert_one(entry)
        
        
   
    
        