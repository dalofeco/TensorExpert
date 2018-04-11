'''

'''

from Databases import CurrencyPairs
from Databases.Exchanges import Exchanges
from Databases.CryptoMongoHelper import CryptoMongoHelper
from utils.Logger import Logger

# Class defining crypto data retrieval and analysis
class CryptoAnalytics():
    
    
    # Constructor for CryptoAnalyitics
    #
    # PARAMETERS:
    #   exchange: <string> - defines exchange to analyze
    #
    def __init__(self, exchange):
        
        # Define logger
        self.LOGGER = ("CryptoAnalytics")
        
        # Make sure exchange is supported
        if not (exchange in Exchanges.keys()):
            self.LOGGER.log("Exchange not supported", True)
            raise Exception("Exchange not supported")
            
        # Set exchange class variable
        self.exchange = exchange
                
        # Initialize a the db helper for crypto data
        self.mongoHelper = CryptoMongoHelper(exchange)
        
        
    # Get prices for defined currency pair and exchange in defined interval
    # 
    # PARAMETERS:
    #   currencyPair - <string>
    #   interval - (<number>,<number>) : (startTime, endTime)
    #   
    def _getIntervalPriceEntries(self, currencyPair, interval):
        
        # Init to empty list
        prices = [];

        # Make sure currency pair is in exchange
        if (currencyPair in Exchanges[self.exchange]['currencyPairs']):

            # Get the priceEntries from the mongo helper
            priceEntries = self.mongoHelper.getIntervalPrices(currencyPair, interval)

            # Make sure entries were returned
            if (priceEntries):

                # Get all entries for currency pair defined
                for priceEntry in priceEntries:
                    prices.append(priceEntry)
                
        return prices
    
    
    
    # Gets price data for defined interval, currencyPair and exchange
    #
    # PARAMETERS:
    #   currencyPair - <string>
    #   interval - (<number>,<number>) : (startTime, endTime)
    # RETURNS:
    #   array of prices - [{ 'price': <float>, 'exchange': <string>, 'time': <float> }]
    #
    def getIntervalPrices(self, currencyPair, interval):
        
        # Max num of prices to return
        MAX_PRICES = 1000;
        
        # Init to empty array
        prices = []
        
        # Get price entries from database via class method
        priceEntries = self._getIntervalPriceEntries(currencyPair, interval)
        
        # Define interval to 
        interval = len(priceEntries) // MAX_PRICES
        
        # Make sure interval never zero or negative
        if (interval <= 0):
            interval = 1
        
        # Initialize counter to 0
        counter = 0

        # Iterate through all entries
        for entry in priceEntries:
    
            # Only add a price entry every defined interval
            if (counter % interval == 0):

                # Get the price and append to list
                price = {}
                price['time'] = entry['time']
                price['price'] = entry['price']
                prices.append(price)
                
            # Increment counter
            counter += 1;
            
            
        # Finally, return
        return prices
        
    
