'''
CryptoMongoHelper.py by Dalofeco

The CryptoMongoHelper class provides a helper class for accessing data stored
within the CryptoPrices MongoDB instance. Contains helpers for accessing Crypto data.


'''

import time, datetime
from pymongo import MongoClient
from Constants.Exchanges import Exchanges
from Databases.MongoHelper import MongoHelper
from utils.Logger import Logger
from utils import Safe

# Database helper class for accessing data stored in an exchange's
# database, providing convenient read-only functions
class CryptoMongoHelper(MongoHelper):
    
    # Constructor class for instantiating a CryptoMongoHelper
    # Creates a client to connect to the MongoDB and saves all 
    # currency pairs supplied by parameter
    #
    # PARAMETERS:
    #   currencyPairs: array of CurrencyPairs string constants from Exchanges.CurrencyPairs
    #
    
    # Define db name as class variable 
    # _TICKER_DB_NAME = "CryptoTickers"
    
    # Define expected keys for each entry as a class variable
    _EXPECTED_HOUR_KEYS = ['sum', 'count', 'average', 'minutes']
    _EXPECTED_MINUTE_KEYS = ['sum', 'count', 'average', 'seconds']
    _EXPECTED_SECOND_KEYS = ['price', 'best_bid', 'best_ask', 'volume_24h']
    
    
    # Constructor for creating an instance of CryptoTickerMongoHelper
    # Initializes a connection to the MongoDB server 
    #
    def __init__(self, exchange):
        
        # Define a LOGGER
        self.LOGGER = Logger(exchange + "-CryptoMongoHelper")
        
        # Make sure supplied exchange is supported
        if exchange not in Exchanges.keys():
            
            self.LOGGER.log("Exchange not supported", True)
            raise Exception("Exchange not supported")
            
            
        # Initialize db 
        self.connectDatabase(exchange)
        
        
    # Gets prices for the defined interval in seconds provided
    # as a parameter for the currency pairs supplied (precise to the min)
    #
    # PARAMETERS:
    #   currencyPair: <string> - contains currency pair constant defined in Databases.CurrencyPairs
    #   timeInterval - (<number>, <number>): startTime, endTime in seconds for time for prices
    #
    # RETURNS:
    #   prices - [ { price: <float>, time: <float> } ]
    #
    def getIntervalPrices(self, currencyPair, timeInterval):
        
        # Make sure a collection with the name exists
        if currencyPair in self.db.collection_names():

            # Intialize empty prices list
            prices = []

            # Get current time and subtract lookback seconds for start time
            startTime = timeInterval[0]
            endTime = timeInterval[1]
            
            # Define the start and end timeIDs
            startTimeID = self.getTimeID(startTime)
            endTimeID = self.getTimeID(endTime)
            
            # Define minute averages array
            minuteAverages = []
            
            # Get the collection for currency pair
            collection = self.db[currencyPair]
            
            # Query for hour entries in defined time range
            hourDocuments = collection.find(
                {
                    "_id": 
                    {
                        '$gte': startTimeID, 
                        '$lt': endTimeID
                    }, 
                }
            ) 
            
            # Loop through hour documents
            for hourDocument in hourDocuments:
                
                # Get time dict from timeID for hour document
                timeDict = self.getTimeDictFromID(hourDocument['_id'])

                # Loop through the defined minute ranges
                for minute in range(0, 60):
                
                    # Get the min avg
                    minuteAverage = hourDocument['minutes'][minute]['average']
                    
                    # If not zero, save it to array
                    if (minuteAverage != 0):
                        
                        # Get current date
                        date = datetime.datetime(
                            timeDict['year'],
                            timeDict['month'],
                            timeDict['day'],
                            timeDict['hour'],
                            minute,
                            tzinfo=datetime.timezone.utc,
                        );
                        
                        # Define price object to return
                        priceObject = {
                            "time": date.timestamp(),
                            "price": minuteAverage
                        }
                        
                        # Save object to array for future return
                        minuteAverages.append(priceObject)
                        
            # Add the minute averages
            prices = minuteAverages
                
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
    
        
        
    
    # Gets the last N price updates for each currencyPair
    # by querying the database and skipping the rest
    # 
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    #   N: integer defining the last number of prices to fetch
    # RETURNS:
    #   prices - { <currencyPair> : { <entry_data> } }
    #
    def getLastNHoursPrices(self, currencyPairs, N):
        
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
                
    