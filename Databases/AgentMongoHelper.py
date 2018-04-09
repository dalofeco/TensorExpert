'''
MongoHelper.py by Dalofeco

The MongoHelper class provides helper classes for accessing data stored
within the MongoDB instance. Contains Auth and CryptoTicker helpers, for
managing authentication and price ticker data respectively.

March 2018
'''

import datetime

from Databases.Exchanges import Exchanges  
from Databases.MongoHelper import MongoHelper
from utils.Logger import Logger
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
    # _TICKER_DB_NAME = "CryptoTickers2"
    
    # Define expected keys for each entry as a class variable
    _EXPECTED_HOUR_KEYS = ['sum', 'count', 'average', 'minutes']
    _EXPECTED_MINUTE_KEYS = ['sum', 'count', 'average', 'seconds']
    _EXPECTED_SECOND_KEYS = ['price', 'best_bid', 'best_ask', 'volume_24h', 'time']
    
    # Constructor for creating an instance of CryptoTickerMongoHelper
    # Initializes a connection to the MongoDB server 
    #
    # PAREMETERS:
    #   exchange: <string> - defines exchange for data
    #   currencyPairs: <[]> - array of string constants defined in Databases.CurrencyPairs    
    #
    def __init__(self, exchange, currencyPairs):
        
        # Define a LOGGER
        self.LOGGER = Logger(exchange + "-AgentMongoHelper")
        
        # Initialize empty class currency pairs
        self.currencyPairs = []

        # Check exchange is supported
        if exchange not in Exchanges.keys():
            
            # Log error and raise exception
            self.LOGGER.log("Exchange not supported", True);
            raise Exception("Exchange not supported")
            
        # Check all currency pairs
        for currencyPair in currencyPairs:
            
            # Make sure currency pair is supported by exchange
            if (currencyPair in Exchanges[exchange]['currencyPairs']):

                # Append to currency pairs to pay attention to
                self.currencyPairs.append(currencyPair)
        
        # Make sure at least one currency pair is added 
        if (len(self.currencyPairs) == 0):
            raise Exception("No acceptable currency pairs found for CryptoTickerMongoHelper")
                
        # Connect to database, no collection
        self.connectDatabase(exchange);
        
        # Initialize the state of the last hour of prices (if not already initialized)
        # self._initializeHourState();
        
    
    # Adds a price entry to the database
    #
    def addPriceEntry(self, entry, currencyPair):
        
        # Initialize success to false
        success = False
        
        # Make sure currency pair supported
        if (currencyPair not in self.currencyPairs):
            
            # Log and raise exception w/error msg
            errMsg = str(currencyPair) + " not supported by AgentMongoHelper"
            self.LOGGER.log(errMsg, True);
            raise Exception(errMsg)
            
        # Make sure all expected values are supplied in entry
        if not (Safe.keysInDict(entry, self._EXPECTED_SECOND_KEYS)):
            
            # Log and raise exception w/error msg
            errMsg = str(currencyPair) + " entry does not have all necessary keys."
            self.LOGGER.log(errMsg, True)
            raise Exception(errMsg)
            
        # Get timeID and dict based on time
        timeID = self.getTimeID(entry['time'])
        timeDict = self.getTimeDict(entry['time'])
        
        # Unpack time
        minutes = timeDict['minute']
        seconds = timeDict['second']
            
        # Define the strings to set/get values for specific times
        minuteSetString = "minutes." + str(minutes) + "."
        secondSetString = minuteSetString + "seconds." + str(seconds) + "."
            
        # Try to find the document for the hour
        hourDocument = self.db[currencyPair].find_one(
            { "_id": timeID },
            
            # Result set schema
            {
                "count": 1,
                "sum": 1,
            }
        )
        
        # Define current hour stats
        hourSum = 0
        hourCount = 0
        
        # Define current minute stats
        minuteSum = 0
        minuteCount = 0
        
        # If the document does not exist
        if (not hourDocument):
            
            # Preallocate entry on DB with default values 
            self._initializeHourEntry(timeID, currencyPair)
            
        # If document was read, get these values from document
        else:
            
            # Read hour and min stats from hour doc
            hourSum = float(hourDocument['sum'])
            hourCount = int(hourDocument['count'])
            
        
            # Read the minute sum and count
            minuteDocument = self.db[currencyPair].find_one(
            # Query the document by ID for specified hour
            {
                "_id": timeID,
                minuteSetString + "sum": {"$exists": 1}
            }, 
            # Schema of result set    
            {
                "sum": 1,
                "count": 1
            })
            
            if not minuteDocument:
                self.LOGGER.log("Could not retrieve minute document!", True)
                raise Exception("Could not retrieve minute document!")
                
            # Get values from document
            minuteSum = float(minuteDocument['sum'])
            minuteCount = int(minuteDocument['count'])
            
            
        # Update minute sum and count
        minuteSum += float(entry['price'])
        minuteCount += 1
        
        # Update hour sum and count
        hourSum += float(entry['price'])
        hourCount += 1
    
        # Calculate new averages
        minuteAverage = minuteSum / minuteCount
        hourAverage = hourSum / hourCount    
        
        # Update results
        results = self.db[currencyPair].update_one(
            # Update the entry for the given time ID
            {"_id": timeID},
            
            # Perform the following operations
            {
                # Set the following values to defined value
                "$set": {
                    # Set all of second price entries for current second
                    secondSetString + "price": entry['price'],
                    secondSetString + "volume_24h": entry["volume_24h"],
                    secondSetString + "best_ask": entry["best_ask"],
                    secondSetString + "best_bid": entry["best_bid"],
                    secondSetString + "time": entry["time"],
                    
                    # Update minute average, sum and count
                    minuteSetString + "average": minuteAverage,
                    minuteSetString + "sum": minuteSum,
                    minuteSetString + "count": minuteCount,
                    
                    # Update hour average, sum and count
                    "average": hourAverage,
                    "sum": hourSum,
                    "count": hourCount,
                },
                # Update max values
                "$max": {
                    # Update max for minute
                    minuteSetString + "maximum": entry['price'],
                    # Update max for hour
                    "maximum": entry['price']
                }, 
                # Update min values
                "$min": {
                    # Update min for minute
                    minuteSetString + "minimum": entry['price'],
                    # Update min for hour
                    "minimum": entry['price']
                }
            }
        )
        
        
        # Log if no results
        if (not results):
            # Log to file
            self.LOGGER.log("Could not update entry for " + str(currencyPair), True)
            
        # Results are returned
        else:

            # Make sure modifications were successful to ONE document
            if (results.modified_count == 1):
                
                # Return success
                success = True

            elif (results.modified_count > 1):
                # Woah, updated more than one document
                errMsg = "Woah.. Updated more than one document for " + str(currencyPair)
                self.LOGGER.log(errMsg, True)
                raise Exception(errMsg)
            else:
                # Third option
                errMsg = "Couldn't find the specified document for updating " + str(currencyPair)
                self.LOGGER.log(errMsg, True)
                raise Exception(errMsg)
                
        return success
        
    
    
    # Initialize the day entry for the specified timeID by
    # preallocating the schema in the MongoDB collection
    #
    def _initializeHourEntry(self, timeID, currencyPair):
                
        # Define a new hour entry with default values
        hourEntry = {
            "_id": timeID,
            "average": 0,
            "minimum": 0,
            "maximum": 0,
            "sum": 0,
            "count": 0,

            "minutes": []
        }

        # For each minute of the hour
        for i in range(0, 60):

            # Define a new minute entry with default values
            minuteEntry = {
                "average": 0,
                "minimum": 0,
                "maximum": 0,
                "sum": 0,
                "count": 0,

                "seconds": []
            }

            # For each second of the minute
            for ii in range(0, 60):

                # Define a standard price second entry with default values
                secondEntry = {
                    "price": 0,
                    "volume_24h": 0,
                    "best_bid": 0,
                    "best_ask": 0,
                    "time": 0,
                }

                # Add each second entry to the minuteEntry 
                minuteEntry["seconds"].append(secondEntry)

            # Add each minuteEntry to the hourEntry
            hourEntry["minutes"].append(minuteEntry)

        # Add the newly initialized entry to the database
        self.db[currencyPair].insert_one(hourEntry)
        self.LOGGER.log("Added new hour state to DB for: " + currencyPair, True)
    
    
    
   
    
        