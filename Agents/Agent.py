import sys
from Databases.MongoHelper import MongoHelper
from Databases.Exchanges import Exchanges

class Agent():
    
    def __init__(self, exchange, currencyPairs):
                
        # Make sure exchange and currency pair are acceptable
        if (exchange not in Exchanges.keys()):
            raise Exception("Invalid exchange supplied to Agent")    
            sys.exit()
            
        # Mongo helpers for each currency pair
        self.mongoHelpers = {}
        
        # For each currency pair, make sure they're acceptable
        for currencyPair in currencyPairs:
            if currencyPair not in Exchanges[exchange]['currencyPairs']:
                raise Exception("Invalid currency pair supplied: " + currencyPair)
                sys.exit()
                
            # Add mongo helper for currency pair
            self.mongoHelpers[currencyPair] = MongoHelper(exchange, currencyPair);

                
        # Save currency pair and exchange
        self.EXCHANGE = exchange
        self.CURRENCY_PAIRS = currencyPairs
        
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
        
        