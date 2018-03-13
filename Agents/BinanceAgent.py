import asyncio, websockets
import functools, json
import time, datetime
from Agents.Agent import Agent
from utils import Safe

class BinanceAgent(Agent):
    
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
        
        # print("BIN: Connecting to:", feed_url)
    
        # Connect websocket 
        async with websockets.connect(feed_url) as binanceWebsocket:
            
            # Send subscription msg
            await binanceWebsocket.send("Hello World!")
            
            print("BIN: Listening..")
            
            # Mark as active for looping stop
            self.active = True
            
            # Loop until inactive is flagged
            while self.active:

                # Recieve messages
                msg = await binanceWebsocket.recv()

                self.handleMessage(msg)
            

    # Handles message recieved via socket
    def handleMessage(self, msg):
        
        try:
            msg = json.loads(msg)
        except ValueError:
            print("BIN: Invalid json response recieved: ")
            print(msg)
            return False
        
        # Must have stream name and data entry
        if Safe.keysInDict(msg, ["stream", "data"]):
        
            # Get the first half of channel name (currencyPair)
            currencyPair = msg["stream"].split("@")[0]
            
            # For storing data
            data = {}
            
            # Get all the DATAAAA
            msgData = msg["data"]
            
            data['bestAsk'] = {'price': float(msgData['a']), 'amount': float(msgData['A']) }
            data['bestBid'] = {'price': float(msgData['b']), 'amount': float(msgData['B']) }
            data['24hrLow'] = float(msgData['l'])
            data['24hrHigh'] = float(msgData['h'])
            data['24hrAvgPrice'] = float(msgData['w'])
            data['24hrPriceChange'] = float(msgData['p'])
            data['24hrPriceChangePct'] = float(msgData['P'])
            data['time'] = msgData["E"]
            data['price'] = ((float(msgData['a']) * float(msgData['A'])) + (float(msgData['b']) * float(msgData['B']))) / (float(msgData['A']) + float(msgData['B']))
            
            # MATCH currency pair with local currency pairs stripped without "_"
            for pair in self.CURRENCY_PAIRS:
                
                # If pair is equal to currencyPair without _
                if (pair.replace("-", "") == currencyPair.upper()):
                    
                    self.writeTickerJSON(data, pair)
                    
                    # Add data to mongo db
                    self.mongoHelpers[pair].addPriceEntry(data)
                    
                    # Add msg counter
                    self.msgCounter += 1
                                        
                    print("BIN: Added entry to: " + pair + " - {}".format(data['24hrAvgPrice']))
                    return True
                
            print("BIN: Currency pair not found")
            return False
                    
        else:
            print("BIN: Stream and Data fields not in socket stream")
            return False

                
        