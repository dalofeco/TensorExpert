'''

'''

from Databases import CurrencyPairs
from Constants.Exchanges import Exchanges
from Constants.MediaSources import MediaSources
from Databases.CryptoMongoHelper import CryptoMongoHelper
from Databases.MediaMongoHelper import MediaMongoHelper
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
        self.cryptoMongoHelper = CryptoMongoHelper(exchange)
        self.mediaMongoHelper = MediaMongoHelper()
        
        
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
            priceEntries = self.cryptoMongoHelper.getIntervalPrices(currencyPair, interval)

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
    #   timeInterval - (<number>,<number>) : (startTime, endTime)
    # RETURNS:
    #   array of prices - [{ 'price': <float>, 'exchange': <string>, 'time': <float> }]
    #
    def getIntervalPrices(self, currencyPair, timeInterval):
        
        # Max num of prices to return
        MAX_PRICES = 1000;
        
        # Init to empty array
        prices = []
        
        # Get price entries from database via class method
        priceEntries = self._getIntervalPriceEntries(currencyPair, timeInterval)
        
        # Define iteration interval to 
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
    
            
        
    # Get media entries in defined interval
    # 
    # PARAMETERS:
    #   interval - (<number>,<number>) : (startTime, endTime)
    #   
    def _getIntervalMediaEntries(self, interval):
        
        # Init to empty list
        media = [];

        # For each available source
        for source in MediaSources['RSS']:
            
            # Get media entries for the specified source and interval
            entries = self.mediaMongoHelper.getIntervalEntries(source, interval)
            
            # Make sure entries are returned
            if (entries):
                
                # Append entries to media list 
                for entry in entries:
                    media.append(entry)
                
        return media
    
    
    # Gets media data for defined time interval
    #
    # PARAMETERS:
    #   interval - (<number>,<number>) : (startTime, endTime)
    # RETURNS:
    #   array of media - [{ 'title': <string>, 'author': <string>, 
    #                       'summary': <string>, 'time': <float>, 
    #                       'source': <string>, 'url': <string> }]
    #
    def getIntervalMediaEntries(self, interval):
        
        # Max num of media entries to return
        MAX_MEDIA = 100;
        
        # Init to empty array
        media = []
        
        # Get price entries from database via class method
        mediaEntries = self._getIntervalMediaEntries(interval)
        
        # Define interval to 
        interval = len(mediaEntries) // MAX_MEDIA
        
        # Make sure interval never zero or negative
        if (interval <= 0):
            interval = 1
        
        # Initialize counter to 0
        counter = 0

        # Iterate through all entries
        for entry in mediaEntries:
    
            # Only add a media entry every defined interval
            if (counter % interval == 0):

                # Append the media entry to list
                media.append(entry)
                
            # Increment counter
            counter += 1;
            
            
        # Finally, return
        return media
        
    
