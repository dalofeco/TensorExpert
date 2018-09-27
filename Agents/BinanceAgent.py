import asyncio, websockets
import time, datetime, json

from Agents.Agent import Agent
from utils.Logger import Logger
from utils import Safe

class BinanceAgent(Agent):
    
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
                    
                    # Add msg counter
                    self.msgCounter += 1
                                 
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

                
        