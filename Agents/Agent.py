import sys, time
from Databases.MongoHelper import CryptoTickerMongoHelper
from Databases.Exchanges import Exchanges
import datetime, json

class Agent():
    
    def __init__(self, exchange, currencyPairs):
                
        # Make sure exchange and currency pair are acceptable
        if (exchange not in Exchanges.keys()):
            raise Exception("Invalid exchange supplied to Agent")    
            sys.exit()
            
        # For each currency pair, make sure they're acceptable
        for currencyPair in currencyPairs:
            if currencyPair not in Exchanges[exchange]['currencyPairs']:
                raise Exception("Invalid currency pair supplied: " + currencyPair)
                sys.exit()
        
        # Mongo helper for all currency pairs
        self.mongoHelper = CryptoTickerMongoHelper(currencyPairs)
                
        # Save currency pairs and exchange
        self.EXCHANGE = exchange
        self.CURRENCY_PAIRS = currencyPairs
        
        # Initialize msgCounter
        self.msgCounter = 0
        
        # Call overridable constructor
        self.__constructor__()
        
    def __constructor__(self):
        # Override this method instead of overriding __init__ constructor 
        pass
    
    async def periodicRestart(self, hours):
        
        # Loop infinitely
        while True:
            
            # Sleep defined hours (in seconds), then stop
            time.sleep(60 * 60 * hours)
            self.stop()
            
            # Wait 5 seconds, and start agent
            time.sleep(5)
            self.start()
            
    
    def start(self):
        # Override this method 
        pass
        
    # Changes class variable to stop loop
    def stop(self):
        # Can override
        self.active = False
    
    
    def writeTickerJSON(self, data, pair):    
        with open("WebInterface/tickers/" + self.EXCHANGE + "-" + pair + ".json", 'w+') as writeFile:
            writeFile.write(json.dumps(data))
            writeFile.close()
            
            
    # Returns a time string for logging
    def timeString(self):
        return datetime.datetime.today().strftime("(%m/%d/%y - %H:%M:%S)" ) 