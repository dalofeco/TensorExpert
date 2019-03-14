'''
CryptoAgent.py by Dalofeco

Declares a CryptoAgent base class with asynchronous functionalty with connection
to a CryptoAgentMongoHelper instance for communication with MongoDB database.

Declarations for subclasses specific to exchanges are found in this file.

CryptoAgent
|--GDAXAgent
|--BinanceAgent
'''

import asyncio
import websockets
import time
import json
from Databases.CryptoAgentMongoHelper import CryptoAgentMongoHelper
from Constants.Exchanges import Exchanges
from Agents.Agent import Agent
from utils.Logger import Logger
from utils import Safe


# ----------------------------------------- #
#          CryptoAgent Base Class           #
# ----------------------------------------- #
class CryptoAgent(Agent):
    
    def __init__(self, exchange, currencyPairs):

        # Call superclass constructor
        super().__init__()

        # Initialize logger instance
        self.LOGGER = Logger("CryptoAgent", console=True)

        # Make sure exchange and currency pair are acceptable
        if exchange not in Exchanges.keys():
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

    async def run(self):
        # Override this method
        pass

    def writeTickerJSON(self, data, pair):
        with open("WebInterface/tickers/" + self.EXCHANGE + "-" + pair + ".json", 'w+') as writeFile:
            writeFile.write(json.dumps(data))
            writeFile.close()


# ----------------------------------------- #
#               BINANCE AGENT               #
# ----------------------------------------- #
class BinanceAgent(CryptoAgent):

    def __init__(self, exchange, currencyPairs):

        # Call superclass constructor
        super().__init__(exchange, currencyPairs)

        # Create logger class
        self.LOGGER = Logger("BinanceAgent", console=True)

        # Generate the wss url
        # individual_feed_url = "wss://stream.binance.com:9443/ws/" + currencyPair + "@ticker"
        # all_tickers_feed_url = "wss://stream.binance.com:9443/ws/!ticker@arr"

        # Define feed wss url
        self.feed_url = "wss://stream.binance.com:9443/stream?streams="

        # For every currency pair
        for currencyPair in self.CURRENCY_PAIRS:

            # Remove the dash from currency pair for url
            currencyPair = currencyPair.replace("-", "")

            # Make sure it's lower case
            currencyPair = currencyPair.lower()

            # Add pair to url
            self.feed_url += currencyPair + "@ticker/"

        # Remove trailing "/"
        self.feed_url = self.feed_url[:-1]

    # Defines the running functionality of the agent
    async def run(self):

        try:
            # Connect websocket
            async with websockets.connect(self.feed_url) as binanceWebsocket:

                # Send subscription msg
                # await binanceWebsocket.send("Hello World!")

                # Log start to file
                self.LOGGER.log("Started listening..")

                # Loop until inactive is flagged
                while self.active:

                    # Try to receive message but listen for timeout
                    try:

                        # Receive messages with 20 sec timeout
                        msg = await asyncio.wait_for(binanceWebsocket.recv(), timeout=20)

                    # No data in 20 seconds, check connection
                    except asyncio.TimeoutError:
                        # Disconnect
                        self.active = False
                        break

                    # Got message
                    else:
                        # Handle the message
                        await self.handleMessage(msg)

                # Log stop message
                self.LOGGER.log("Agent stopped.")

        # Catch connection closed exceptions
        except websockets.exceptions.ConnectionClosed as ex:
            self.LOGGER.log("Websocket disconnected.")
            self.LOGGER.log(str(ex))

        # Catch exceptions and log to file
        except Exception as ex:
            self.LOGGER.logException(ex, "Error in run loop.")

        await asyncio.sleep(5)

    # Handles message received via socket
    async def handleMessage(self, msg):

        try:
            msg = json.loads(msg)
        except ValueError:
            self.LOGGER.logError("Invalid json response received: ")
            self.LOGGER.logError(str(msg))
            return False
        except Exception as e:
            self.LOGGER.logException(e, "Error decoding json message")
            return False

        try:

            # Must have stream name and data entry
            if Safe.keysInDict(msg, ["stream", "data"]):

                # Get the first half of channel name (currencyPair)
                currencyPair = msg["stream"].split("@")[0]

                # Get all the DATAAAA
                msgData = msg["data"]

                # Calculate weight avg price based on amount and price of split in buy/sell orders
                price = ((float(msgData['a']) * float(msgData['A'])) + (float(msgData['b']) * float(msgData['B']))) / (float(msgData['A']) + float(msgData['B']))

                # Generate a currency pair string in format: [BTC-USD]
                # currencyPairString = (currencyPair[0:-3] + "-" + currencyPair[-3:]).upper()

                # Create db entry
                tickerDbEntry = {
                    'time': time.time(),
                    'price': price,
                    'best_ask': float(msgData['a']),
                    'best_bid': float(msgData['b']),
                    'volume_24h': float(msgData['q']),
                }

                # Initialize pair to empty
                pair = ""

                # MATCH currency pair with local currency pairs stripped without "-"
                for pair in self.CURRENCY_PAIRS:

                    # If pair is equal to currencyPair without "-"
                    if pair.replace("-", "") == currencyPair.upper():

                        # Write ticker data to JSON file for quick access
                        # self.writeTickerJSON(tickerDbEntry, pair)

                        # Add data to mongo db
                        await self.mongoHelper.addPriceEntry(tickerDbEntry, pair)

                        # Log to console
                        self.LOGGER.log(pair + " - {}".format(price))
                        return True

                # Log to file log
                self.LOGGER.logError("Currency pair not found: {}".format(str(pair)))
                return False

            else:
                # Log to file log
                self.LOGGER.logError("Stream and data fields not in socket stream")
                return False

        except Exception as e:
            self.LOGGER.logException(e, "Could not handle message!")
            return False


# ----------------------------------------- #
#               GDAX AGENT                  #
# ----------------------------------------- #
class GDAXAgent(CryptoAgent):
    
    # Constructor
    def __init__(self, exchange, currencyPairs):

        # Call superclass constructor
        super().__init__(exchange, currencyPairs)

        # Define logger
        self.LOGGER = Logger("GDAXAgent", console=True)

        # Define feed url
        self.feed_url = "wss://ws-feed.gdax.com"

    # Starts connection and active listening forever
    #
    async def run(self):

        # Catch connection exceptions
        try:

            # Initiate websocket
            async with websockets.connect(self.feed_url) as gdaxWebsocket:

                # Subscribe msg for GDAX
                subscribe_msg = {
                    "type": "subscribe",
                    "product_ids": self.CURRENCY_PAIRS,
                    "channels": ["ticker"]
                }

                # Send subscribe message
                await gdaxWebsocket.send(json.dumps(subscribe_msg))

                # Infinite loop while active
                while self.active:

                    # For timeout errors
                    try:
                        # Receive a message and handle it
                        msg = await asyncio.wait_for(gdaxWebsocket.recv(), timeout=20)

                    # No data in 20 sec, check connection
                    except asyncio.TimeoutError:
                        self.active = False
                        break

                    # Got message
                    else:
                        # Handle message
                        await self.handleMessage(msg)

                # Log stop message
                self.LOGGER.log("Agent successfully stopped.")

        # Catch connection closed exceptions
        except websockets.exceptions.ConnectionClosed as ex:
            self.LOGGER.logException(ex, "Websocket disconnected..")

        # Catch keyboard interrupt and log
        except KeyboardInterrupt:
            self.LOGGER.log("Keyboard interrupt... stopping.")
            return

        # Catch exceptions and log to file
        except Exception as ex:
            self.LOGGER.logException(ex, "Error in run loop.")

        await asyncio.sleep(5)

    ################################################
    # Override websocket client methods for events #
    ################################################
    # Websocket message handling function
    #
    # PARAMETERS:
    #   msg: <string> - raw incoming websocket text message 
    #
    async def handleMessage(self, msg):

        try:
            # Parse json response
            msgObject = json.loads(msg)

        except ValueError:
            self.LOGGER.logError("Invalid json response recieved: {}".format(str(msg)))
            return False

        try:

            # Make sure message is proper and as expected
            if Safe.keysInDict(msgObject, ['type']):

                # Only store ticker messages
                if msgObject['type'] == 'ticker':

                    # Guaranteed keys sure everything else is in there
                    if Safe.keysInDict(msgObject, ['price', 'volume_24h', 'low_24h', 'high_24h',
                                                   'product_id', 'best_bid', 'best_ask']):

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
                        # self.writeTickerJSON(tickerDbEntry, currencyPair)

                        # Get mongo helper for defined product id and add price entry
                        await self.mongoHelper.addPriceEntry(tickerDbEntry, currencyPair)

                        # Log message
                        self.LOGGER.log(msgObject['product_id'] + ": {}".format(tickerDbEntry['price']))

                else:
                    self.LOGGER.log("Ignoring non-ticker message: " + str(msgObject))

            else:
                self.LOGGER.logError("Message type unknown")

        except Exception as e:
            self.LOGGER.logException(e, "Could not handle message")

# End of GDAXAgent class definition
