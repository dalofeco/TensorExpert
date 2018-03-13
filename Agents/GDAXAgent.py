import asyncio, websockets
import functools, json
import time, datetime
from Agents.Agent import Agent
from utils import Safe      


class GDAXAgent(Agent):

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

                print("Agent successfully stopped.")
                return
            
            except KeyboardInterrupt:
                print("Keyboard interrupt... stopping.")
                return;
            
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
                if (Safe.keysInDict(msgObject, ['price', 'volume_24h', 'low_24h', 'high_24h', 'side',
                                                     'product_id', 'volume_30d', 'best_bid', 'last_size', 
                                                     'best_ask', 'open_24h', 'last_size', 'trade_id'])):
            
                    # Create db entry
                    priceDbEntry = {
                        'time': time.time(),
                        'timeString': str(datetime.datetime.now()),
                        'side': msgObject['side'],
                        'price': msgObject['price'],
                        'last_size': msgObject['last_size'],
                        'best_ask': msgObject['best_ask'],
                        'best_bid': msgObject['best_bid'],
                        'open_24h': msgObject['open_24h'],
                        'high_24h': msgObject['high_24h'],
                        'low_24h': msgObject['low_24h'],
                        'volume_24h': msgObject['volume_24h'],
                        'volume_30d': msgObject['volume_30d'],
                        'trade_id': msgObject['trade_id']
                    }
                    
                    self.writeTickerJSON(priceDbEntry, msgObject["product_id"])

                    # Get mongo helper for defined product id and add price entry
                    self.mongoHelpers[msgObject["product_id"]].addPriceEntry(priceDbEntry)
                    
                    # Log message
                    print(str(priceDbEntry['timeString']) + "- " + msgObject['product_id'] + ": {}".format(priceDbEntry['price']))

                    
            else:
                print("GDAX: Ignoring non-ticker message")
                print(msgObject)
                
        else:
            print("GDAX: Message type unknown");
        
    

# End of GDAXAgent class definition
