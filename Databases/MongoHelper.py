'''
MongoHelper.py by Dalofeco

The MongoHelper class provides helper functions for accessing data stored
within the MongoDB instance. Specific for a single exchange and currency pair.

March 2018
'''

import time, sys
from pymongo import MongoClient
from Databases.Exchanges import Exchanges

# Ticker Database name
TICKER_DB_NAME = "CryptoTicker"

# Define the URL for the MongoDB server
MONGO_HOST = '192.168.0.102';
MONGO_PORT = 27017

# Helper for 
class MongoHelper():
    
    # Constructor
    def __init__(self, currencyPairs):
        
        self.currencyPairs = []

        # Check all exchanges
        for exchange in Exchanges:
            # Check all currency pairs
            for currencyPair in currencyPairs:
                # Make sure currency pair is supported by exchange
                if (currencyPair not in Exchanges[exchange]['currencyPairs']):
                    print("{0} is not supported in {1} exchange.".format(currencyPair, exchange))
                else:
                    # Make sure not in currency pairs
                    if not (currencyPair in self.currencyPairs):
                        self.currencyPairs.append(currencyPair)
            
        
        # Initialize MongoClient
        self.client = MongoClient(MONGO_HOST, MONGO_PORT)

        # Get the database from mongo
        self.db = self.client["CryptoTickers"];
                                  
        
    # Adds open order to mongodb
    def addPriceEntry(self, entry):
        
        # Get currency pair
        currencyPair = entry['currencyPair']
        
        # Entry in correct collection
        self.db[currencyPair].insert_one(entry)
        
        
    # Gets the last N price updates for each currencyPair
    def getLastNPrices(self, currencyPairs, N):
        
        prices = {}
        
        startTime = time.time()
        
        # Get all names for collections (equal to currency pair names)
        collectionNames = self.db.collection_names()
        
        for currencyPair in currencyPairs:
            if (currencyPair in collectionNames):
                
                # Get collection for currency pair
                collection = self.db[currencyPair]
                
                # Get last N prices and add to prices object
                prices[currencyPair] = list(collection.find().skip(collection.count() - N))

                # For each element
                for element in prices[currencyPair] :
                    
                    # Remove mongo id
                    del element["_id"]
                
                
                
        # Logging
        print("Got last {0} prices for {1} currencies in {2} seconds.".format(N, len(currencyPairs), time.time()-startTime))
                
        return prices
                
    # Gets prices for the last defined seconds
    def getLastSecondsPrices(self, currencyPairs, seconds):
        
        prices = {}
        
        collectionNames = self.db.collection_names()
        
        # Get current time and subtract lookback seconds for start time
        currentTime = time.time()
        startTime = currentTime-seconds
        
        for currencyPair in currencyPairs:
            if currencyPair in collectionNames:
        
                # Get the collection
                collection = self.db[currencyPair]
                
                # Return items in defined time range
                prices[currencyPair] = collection.find({"time": {'$gt': startTime, '$lt': currentTime}})

        # Logging
        print("Got prices for {0} currencies in the last {1} seconds in {2} seconds.".format(len(currencyPairs), seconds, time.time()-startTime))
        
        return prices
            
                          
    # Returns the price arrays
    def getLastPrice(self, currencies):
        return self.getLastNPrices(currencies, 1)
    
        