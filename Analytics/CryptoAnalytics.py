'''

'''

from Databases import CurrencyPairs
from Databases.Exchanges import Exchanges
from Databases.CryptoMongoHelper import CryptoMongoHelper

# Class defining crypto data retrieval and analysis
class CryptoAnalytics():
    
    def __init__(self, exchange, currencyPair):
                
        # Initialize a the db helper for crypto data
        self.mongoHelper = CryptoMongoHelper()
        
        
    # Get prices for defined currency pair and exchange in defined interval
    # 
    # PARAMETERS:
    #   currencyPair - <string>
    #   exchange - <string>
    #   interval - (<number>,<number>) : (startTime, endTime)
    #   
    def _getIntervalPriceEntries(self, currencyPair, exchange, interval):
        
        # Init to empty list
        prices = [];
        
        # Make sure exchange is supported
        if (exchange in Exchanges.keys()):
            
            # Make sure currency pair is in exchange
            if (currencyPair in Exchanges[exchange]['currencyPairs']):
                
                # Get the priceEntries from the mongo helper
                priceEntries = self.mongoHelper.getIntervalPrices([currencyPair], interval)
                                
                # Make sure entries were returned
                if (priceEntries):
                    
                    # Get all entries for currency pair defined
                    for priceEntry in priceEntries[currencyPair]:
                        prices.append(priceEntry)
                
        return prices
    
    
    
    # Gets price data for defined interval, currencyPair and exchange
    #
    # PARAMETERS:
    #   currencyPair - <string>
    #   exchange - <string>
    #   interval - (<number>,<number>) : (startTime, endTime)
    # RETURNS:
    #   array of prices - [{ 'price': <float>, 'exchange': <string>, 'time': <float> }]
    #
    def getIntervalPrices(self, currencyPair, exchange, interval):
        
        # Max num of prices to return
        MAX_PRICES = 1000;
        
        # Init to empty array
        prices = []
        
        # Get price entries from database via class method
        priceEntries = self._getIntervalPriceEntries(currencyPair, exchange, interval)
        
        # Define interval to 
        interval = len(priceEntries) // MAX_PRICES
        
        # Initialize counter to 0
        counter = 0

        # Iterate through all entries
        for entry in priceEntries:
    
            # Only add a price entry every defined interval
            if (counter % interval == 0):

                # Get the price and append to list
                price = {}
                price['price'] = entry['price']
                price['exchange'] = entry['exchange']
                price['time'] = entry['time']
                prices.append(price)
                
            # Increment counter
            counter += 1;
            
            
        # Finally, return
        return prices
        
    
