'''
CryptoAgent.py by Dalofeco

Declares a CryptoAgent base class with asynchronous functionalty with connection
to a CryptoAgentMongoHelper instance for communication with MongoDB database.

Declarations for subclasses specific to exchanges are found in this file.

CryptoAgent
|--GDAXAgent
|--BinanceAgent
'''

import asyncio, websockets
import time, datetime, json
from Databases.CryptoAgentMongoHelper import CryptoAgentMongoHelper
from Databases.Exchanges import Exchanges
from utils.Logger import Logger
from utils import Safe

##### ----------------------------------------- #####
#####          CryptoAgent Base Class           #####
##### ----------------------------------------- #####
class CryptoAgent():
    
    def __init__(self, exchange, currencyPairs):
                
        # Make sure exchange and currency pair are acceptable
        if (exchange not in Exchanges.keys()):
            raise Exception("Invalid exchange supplied to CryptoAgent")    
            
        # For each currency pair, make sure they're acceptable
        for currencyPair in currencyPairs:
            if currencyPair not in Exchanges[exchange]['currencyPairs']:
                raise Exception("Invalid currency pair supplied: " + currencyPair)
        
        # Mongo helper for all currency pairs
        self.mongoHelper = CryptoAgentMongoHelper(exchange, currencyPairs)
                
        # Save currency pairs and exchange
        self.EXCHANGE = exchange
        self.CURRENCY_PAIRS = currencyPairs
        
        # Call overridable constructor
        self.__constructor__()
        
    def __constructor__(self):
        # Override this method instead of overriding __init__ constructor 
        pass
    
    #
    # Async restart of agent periodically (every x hours)
    #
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
            
            
##### ----------------------------------------- #####
#####               BINANCE AGENT               #####
##### ----------------------------------------- #####

class BinanceAgent(CryptoAgent):
    
    def __constructor__(self):
        
        # Create logger class
        self.LOGGER = Logger("BinanceAgent")
    
    async def start(self):

        # Generate the wss url
        #individual_feed_url = "wss://stream.binance.com:9443/ws/" + currencyPair + "@ticker"
        #all_tickers_feed_url = "wss://stream.binance.com:9443/ws/!ticker@arr"
        feed_url = "wss://stream.binance.com:9443/stream?streams="
        
        # For every currency pair
        for currencyPair in self.CURRENCY_PAIRS:
            
            # Remove the dash from currency pair for url
            currencyPair = currencyPair.replace("-", "")

            # Make sure it's lower case
            currencyPair = currencyPair.lower()
            
            # Add pair to url
            feed_url += currencyPair + "@ticker/"
            
        # Remove trailing "/"
        feed_url = feed_url[:-1]
        
        # Log to file
        self.LOGGER.log("Connecting to: " + feed_url, True)
        
        # Infinite loop
        while True:
            
            try:
    
                # Connect websocket 
                async with websockets.connect(feed_url) as binanceWebsocket:

                    # Send subscription msg
                    # await binanceWebsocket.send("Hello World!")

                    # Log start to file
                    self.LOGGER.log("Started listening..", True)

                    # Mark as active for looping stop
                    self.active = True

                    # Loop until inactive is flagged
                    while self.active:

                        # Try to recieve message but listen for timeout
                        try:

                            # Recieve messages with 20 sec timeout
                            msg = await asyncio.wait_for(binanceWebsocket.recv(), timeout=20)


                        # No data in 20 seconds, check connection
                        except asyncio.TimeoutError:
                            # Disconnect
                            self.active = False
                            break;

                        # Got message
                        else:
                            # Handle the message
                            self.handleMessage(msg)
                            
                    # Log stop message
                    self.LOGGER.log("Agent succesfully stopped.", True)

                    # Gracefully sleep 2 seconds on disconnect
                    time.sleep(2)
                    
            # Catch connection closed exceptions        
            except websockets.exceptions.ConnectionClosed as ex:
                self.LOGGER.log("Websocket disconnected.", True)
                self.LOGGER.log(str(ex), True)

            # Catch exceptions and log to file
            except Exception as ex:
                self.LOGGER.log(str(ex), True)
                return
            
            
    # Handles message recieved via socket
    def handleMessage(self, msg):
        
        try:
            msg = json.loads(msg)
        except ValueError:
            self.LOGGER.log("Invalid json response recieved: ", True)
            self.LOGGER.log(str(msg), True)
            return False
        
        # Must have stream name and data entry
        if Safe.keysInDict(msg, ["stream", "data"]):
        
            # Get the first half of channel name (currencyPair)
            currencyPair = msg["stream"].split("@")[0]
            
            # Get all the DATAAAA
            msgData = msg["data"]
            
            # Calculate weight avg price based on amount and price of split in buy/sell orders
            price = ((float(msgData['a']) * float(msgData['A'])) + (float(msgData['b']) * float(msgData['B']))) / (float(msgData['A']) + float(msgData['B']))
            
            # Generate a currency pair string in format: [BTC-USD]
            currencyPairString = (currencyPair[0:-3] + "-" + currencyPair[-3:]).upper()
            
            # Create db entry
            tickerDbEntry = {
                'time': time.time(),
                'price': price,
                'best_ask': float(msgData['a']),
                'best_bid': float(msgData['b']),
                'volume_24h': float(msgData['q']),
            }
            
            # MATCH currency pair with local currency pairs stripped without "-"
            for pair in self.CURRENCY_PAIRS:
                
                # If pair is equal to currencyPair without "-"
                if (pair.replace("-", "") == currencyPair.upper()):
                    
                    # Write ticker data to JSON file for quick access
                    self.writeTickerJSON(tickerDbEntry, pair)
                    
                    # Add data to mongo db
                    self.mongoHelper.addPriceEntry(tickerDbEntry, pair)
                                 
                    # Log to console
                    self.LOGGER.log(pair + " - {}".format(price))
                    return True
                
            # Log to file log
            self.LOGGER.log("Currency pair not found: " + str(pair), True)
            return False
                    
        else:
            # Log to file log
            self.LOGGER.log("Stream and data fields not in socket stream", True)
            return False

        
##### ----------------------------------------- #####
#####               GDAX AGENT                  #####
##### ----------------------------------------- #####
     
class GDAXAgent(CryptoAgent):
    
    # Constructor
    def __constructor__(self):
        
        # Define logger
        self.LOGGER = Logger("GDAXAgent");

    # Starts connection and active listening forever
    #
    async def start(self):
        
        # Define feed url
        gdax_feed = "wss://ws-feed.gdax.com"
        
        # Infinite loop
        while True:
            
            # Catch connection exceptions
            try:

                # Initiate websocket
                async with websockets.connect(gdax_feed) as gdaxWebsocket:

                    # Subscribe msg for GDAX
                    subscribe_msg = {
                        "type": "subscribe",
                        "product_ids": self.CURRENCY_PAIRS,
                        "channels": ["ticker"]
                    }

                    # Send subscribe message
                    await gdaxWebsocket.send(json.dumps(subscribe_msg))

                    # Set self as active
                    self.active = True

                    # Infinite loop while active
                    while (self.active):

                        # For timeout errors
                        try:
                            # Recieve a message and handle it
                            msg = await asyncio.wait_for(gdaxWebsocket.recv(), timeout=20)
                            
                        # No data in 20 sec, check connection
                        except asyncio.TimeoutError:
                            self.active = False;
                            break
                        
                        # Got message
                        else:
                            # Handle message
                            self.handleMessage(msg)

                    
                    # Log stop message
                    self.LOGGER.log("Agent successfully stopped.", True)    
                            
                    # Gracefully sleep 2 seconds on disconnect
                    time.sleep(2)
                    
            # Catch connection closed exceptions
            except websockets.exceptions.ConnectionClosed as ex:
                self.LOGGER.log("Websocket disconnected..", True)
                self.LOGGER.log(str(ex), True)
                    
            # Catch keyboard interrupt and log 
            except KeyboardInterrupt:
                self.LOGGER.log("Keyboard interrupt... stopping.", True)
                return;
            
            # Catch all exceptions and log before returning
            except Exception as e:
                self.LOGGER.log(str(e), True)
                return
            
	##################################################
	## Override websocket client methods for events ##
	##################################################

    # Websocket message handling function
    #
    # PARAMETERS:
    #   msg: <string> - raw incoming websocket text message 
    #
    def handleMessage(self, msg):
        # Parse json response
        msgObject = json.loads(msg)
                
        # Make sure message is proper and as expected
        if (Safe.keysInDict(msgObject, ['type'])):
            
            # Only store ticker messages
            if (msgObject['type'] == 'ticker'):
			
                # Guaranteed keys sure everything else is in there
                if (Safe.keysInDict(msgObject, ['price', 'volume_24h', 'low_24h', 'high_24h',
                                                     'product_id', 'best_bid', 'best_ask'])):
            
                    # Get the currency pair
                    currencyPair = msgObject['product_id']
            
                    # Create db entry
                    tickerDbEntry = {
                        'time': time.time(),
                        'price': msgObject['price'],
                        'best_ask': msgObject['best_ask'],
                        'best_bid': msgObject['best_bid'],
                        'volume_24h': msgObject['volume_24h'],
                    }
                    
                    # Write ticker to JSON file for quick easy access
                    self.writeTickerJSON(tickerDbEntry, currencyPair)

                    # Get mongo helper for defined product id and add price entry
                    self.mongoHelper.addPriceEntry(tickerDbEntry, currencyPair)
                    
                    # Log message
                    self.LOGGER.log(msgObject['product_id'] + ": {}".format(tickerDbEntry['price']))

                    
            else:
                self.LOGGER.log("Ignoring non-ticker message: " + str(msgObject), True)
                
        else:
            self.LOGGER.log("Message type unknown");
        
    

# End of GDAXAgent class definition
