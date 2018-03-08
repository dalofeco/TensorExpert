import sys
from Databases.MongoHelper import MongoHelper
from utils import Safe

class Agent():
    
    def __init__(self, exchange, currencyPairs):
        
        # Define the acceptable currency pairs and exchanges to fetch from
        self.ACCEPTABLE_CURRENCY_PAIRS = ['BTC-USD', 'ETH-USD', 'LTC-USD', 'ETH-BTC', 'LTC-BTC'];
        self.ACCEPTABLE_EXCHANGES = ["GDAX"]
                
        # Make sure exchange and currency pair are acceptable
        if (exchange not in self.ACCEPTABLE_EXCHANGES):
            raise Exception("Invalid exchange supplied to Agent")    
            sys.exit()
            
        # Mongo helpers for each currency pair
        self.mongoHelpers = {}
        
        for currencyPair in currencyPairs:
            if currencyPair not in self.ACCEPTABLE_CURRENCY_PAIRS:
                raise Exception("Invalid currency pair supplied: " + currencyPair)
                sys.exit()
                
            # Add mongo helper for currency pair
            self.mongoHelpers[currencyPair] = MongoHelper(exchange, currencyPair);

                
        # Save currency pair and exchange
        self.EXCHANGE = exchange
        self.CURRENCY_PAIRS = currencyPairs
        
        # Safety class - True constructor parameter means debugging mode
        self.safe = Safe.Safe(False);
        
        # Call overridable constructor
        self.__constructor__()
        
    def __constructor__(self):
        # Override this method instead of overriding __init__ constructor 
        pass
    
    def start(self):
        # Override this method 
        pass
        
    # Changes class variable to stop loop
    def stop(self):
        # Can override
        self.active = False
        
        