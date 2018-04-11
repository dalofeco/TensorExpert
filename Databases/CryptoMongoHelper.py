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
from utils.Logger import Logger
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

            # Get time in dictionary format 
            startTimeDict = self.getTimeDict(startTime)
            endTimeDict = self.getTimeDict(endTime)

            # Calculate the differences for each unit
            yearDiff = endTimeDict['year'] - startTimeDict['year']
            monthDiff = endTimeDict['month'] - startTimeDict['month']
            dayDiff = endTimeDict['day'] - startTimeDict['day']
            hourDiff = endTimeDict['hour'] - startTimeDict['hour']
            minuteDiff = endTimeDict['minute'] - startTimeDict['minute']
            secondDiff = endTimeDict['second'] - startTimeDict['second']


            # Calculate time difference in seconds
            timeDifference = endTime - startTime
            timeLeft = timeDifference
            
            # Get current hour and minute
            currentHour = startTimeDict['hour']
            currentMinute = startTimeDict['minute']
            
            # Define starting and ending minute
            startMin = currentMinute
            
            # Define end minute
            endMin = startMin + (timeLeft/60)        
            
            # Cap endMin at 60 since we're checking hourly docs
            if endMin >= 60:
                endMin = 60
            
            # Define the start and end IDs
            startTimeID = self.getTimeID(startTime)
            endTimeID = self.getTimeID(endTime)
            
            # Define minute averages array
            minuteAverages = []
            
            # Get the collection
            collection = self.db[currencyPair]

            # Find and iterate the hour entries in defined time range
            for hourDocument in collection.find(
                {
                    "_id": 
                    {
                        '$gt': startTimeID, 
                        '$lt': endTimeID
                    }, 
                }
            ):   

                # Loop through define minute ranges
                for minute in range(startMin, endMin):
                
                    # Get the min avg
                    minuteAverage = hourDocument['minutes'][minute]['average']
                    
                    # If not zero, save it to array
                    if (minuteAverage != 0):
                        
                        # Define price object to return
                        priceObject = {
                            "time": endTime - timeLeft,
                            "price": minuteAverage
                        }
                        
                        # Save object to array for future return
                        minuteAverages.append(priceObject)
                    
                    # Update current minute after each minute
                    currentMinute = (currentMinute + 1) % 60
                    timeLeft -= 60;
          
                # After all hours, update current hour
                currentHour = (currentHour + 1) % 24
                
                # After the hour is over, starting minute is 0
                startMin = 0
                
                # Define end minute
                endMin = startMin + (timeLeft/60)        

                # Cap endMin at 60 since we're checking hourly docs
                if endMin >= 60:
                    endMin = 60
                    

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
                
    