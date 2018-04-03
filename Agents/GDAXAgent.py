import asyncio, websockets
import functools, json
import time
from Agents.Agent import Agent
from utils.Logger import Logger
from utils import Safe      


class GDAXAgent(Agent):
    
    # Constructor
    def __constructor__(self):
        
        # Define logger
        self.LOGGER = Logger("GDAXAgent");

    # Starts connection and active listening
    async def start(agent):
        
        # Define feed url
        gdax_feed = "wss://ws-feed.gdax.com"
        
        # Initiate websocket
        async with websockets.connect(gdax_feed) as gdaxWebsocket:
        
            subscribe_msg = {
                "type": "subscribe",
                "product_ids": agent.CURRENCY_PAIRS,
                "channels": ["ticker"]
            }
            
            # Send subscribe message
            await gdaxWebsocket.send(json.dumps(subscribe_msg))
        
            # Set agent as active
            agent.active = True
            
            try:
            
                # Infinite loop while active
                while (agent.active):
                    # Recieve a message and handle it
                    msg = await gdaxWebsocket.recv()
                    agent.handleMessage(msg)

                self.LOGGER.log("Agent successfully stopped.", True)
                return
            
            # Catch exceptions and log to file
            except KeyboardInterrupt:
                self.LOGGER.log("Keyboard interrupt... stopping.", True)
                return;
            except Exception as e:
                self.LOGGER.log(str(e), True)
            
	##################################################
	## Override websocket client methods for events ##
	##################################################

    # Message handling function
    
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
            
                    # Create db entry
                    tickerDbEntry = {
                        'time': time.time(),
                        'price': msgObject['price'],
                        'best_ask': msgObject['best_ask'],
                        'best_bid': msgObject['best_bid'],
                        'high_24h': msgObject['high_24h'],
                        'low_24h': msgObject['low_24h'],
                        'volume_24h': msgObject['volume_24h'],
                        'exchange': self.EXCHANGE,
                        'currencyPair': msgObject["product_id"]
                    }
                    
                    # Write ticker to JSON file for quick easy access
                    self.writeTickerJSON(tickerDbEntry, msgObject["product_id"])

                    # Get mongo helper for defined product id and add price entry
                    self.mongoHelper.addPriceEntry(tickerDbEntry)
                    
                    # Log message
                    self.LOGGER.log(msgObject['product_id'] + ": {}".format(tickerDbEntry['price']))

                    
            else:
                self.LOGGER.log("Ignoring non-ticker message: " + str(msgObject), True)
                
        else:
            self.LOGGER.log("Message type unknown");
        
    

# End of GDAXAgent class definition
