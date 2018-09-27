import asyncio, websockets
import time, datetime, json
from Agents.Agent import Agent
from utils.Logger import Logger
from utils import Safe      


class GDAXAgent(Agent):
    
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
