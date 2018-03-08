import time, sys
from pymongo import MongoClient

# Define the acceptable currency pairs and exchanges to fetch from
ACCEPTABLE_CURRENCY_PAIRS = ['BTC-USD', 'ETH-USD', 'LTC-USD', 'ETH-BTC', 'LTC-BTC'];
ACCEPTABLE_EXCHANGES = ["GDAX"]

# Define the URL for the MongoDB server
MONGO_HOST = '127.0.0.1';
MONGO_PORT = 27017

# Helper for 
class MongoHelper():
    
    # Constructor
    def __init__(self, exchange, currencyPair):

        # Make sure exchange is acceptable
        if (exchange not in ACCEPTABLE_EXCHANGES or currencyPair not in ACCEPTABLE_CURRENCY_PAIRS):
            raise Exception("Unacceptable currency pair or exchange supplied to MongoHelper")
            sys.exit()

        # Initialize MongoClient
        self.client = MongoClient(MONGO_HOST, MONGO_PORT)

        # Get the database from mongo
        self.db = self.client[exchange + "_DB"];
        
        # Get the collection from the mongo db
        self.collection = self.db[currencyPair]
        
    # Adds open order to mongodb
    def addPriceEntry(self, dbEntry):
        
        # Add to order mongo collection
        self.collection.insert_one(dbEntry)
        

