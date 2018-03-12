'''
MongoHelper.py by Dalofeco

The MongoHelper class provides helper functions for accessing data stored
within the MongoDB instance. Specific for a single exchange and currency pair.

March 2018
'''

import time, sys
from pymongo import MongoClient
from Databases.Exchanges import Exchanges

# Define the URL for the MongoDB server
MONGO_HOST = '192.168.0.102';
MONGO_PORT = 27017

# Helper for 
class MongoHelper():
    
    # Constructor
    def __init__(self, exchange, currencyPair):

        # Make sure exchange is acceptable
        if (exchange not in Exchanges.keys()):
            raise Exception("Unacceptable exchange supplied to MongoHelper")
            sys.exit()

        # Make sure currency pair is supported by exchange
        if (currencyPair not in Exchanges[exchange]['currencyPairs']):
            raise Exception("Unnaceptable currency pair supplied to MongoHelper")
            sys.exit()
            
        
        # Initialize MongoClient
        self.client = MongoClient(MONGO_HOST, MONGO_PORT)

        # Get the database from mongo
        self.db = self.client[exchange + "_DB"];
        
        # Get the collection from the mongo db
        self.collection = self.db[currencyPair]
                                  
        
    # Adds open order to mongodb
    def addPriceEntry(self, dbEntry):
        self.collection.insert_one(dbEntry)
        
        
    # Gets the prices from X seconds in the past until now
    def getPricesLastSeconds(self, seconds):
        
        # Get current time and subtract lookback seconds for start time
        currentTime = time.time()
        startTime = currentTime-seconds
        
        # Return items in defined time range
        return self.collection.find({"time": {'$gt': startTime, '$lt': currentTime}})
    
                                  
    # Returns only the price 
    def getLastPrice(self):
        return self.getLastNPrices(1)[0]
    
    # Returns only the price
    def getLastNPrices(self, N):
        priceEntries = self.getLastNPriceEntries(N)
        prices = []
        
        
        # Get price and append to array
        for priceEntry in priceEntries:
        
            print(priceEntry)
        
            prices.append(priceEntry['price'])
    
        return prices
                                  
    # Returns the last price entries
    def getLastNPriceEntries(self, N):        
        return self.collection.find().skip(self.collection.count() - N)
        