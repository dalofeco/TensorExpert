"""
CryptoAgent.py by Dalofeco

Declares a CryptoAgent base class with asynchronous functionalty with connection
to a CryptoAgentMongoHelper instance for communication with MongoDB database.

Declarations for subclasses specific to exchanges are found in this file.

CryptoAgent
|--GDAXAgent
|--BinanceAgent
|--KuCoinAgent
"""

import asyncio
import ssl
import time
import json
import uuid
import logging

from tornado.websocket import WebSocketClosedError
from tornado.websocket import websocket_connect 
from tornado.httpclient import HTTPRequest
from tornado.httpclient import AsyncHTTPClient

from Databases.InfluxDB.CryptoAgentInfluxDBHelper import CryptoAgentInfluxDBHelper
from Constants.Exchanges import Exchanges
from Agents.Agent import Agent
from utils import Safe

SSL_CONTEXT = ssl.SSLContext()
SSL_CONTEXT.check_hostname = False
SSL_CONTEXT.verify_mode = ssl.CERT_NONE


# ----------------------------------------- #
#          CryptoAgent Base Class           #
# ----------------------------------------- #
class CryptoAgent(Agent):

    def __init__(self, exchange, currency_pairs):

        # Call superclass constructor
        super().__init__()

        # Initialize logger instance
        self.logger = logging.getLogger("CryptoAgent-{}".format(exchange))

        # Make sure exchange and currency pair are acceptable
        if exchange not in Exchanges.keys():
            raise Exception("Invalid exchange supplied to CryptoAgent")    
            
        # For each currency pair, make sure they're acceptable
        for currencyPair in currency_pairs:
            if currencyPair not in Exchanges[exchange]['currencyPairs']:
                raise Exception("Invalid currency pair supplied: " + currencyPair)

        # Mongo helper for all currency pairs
        self.db_helper = CryptoAgentInfluxDBHelper(exchange, currency_pairs)

        # Save currency pairs and exchange
        self.EXCHANGE = exchange
        self.CURRENCY_PAIRS = currency_pairs

    async def run(self):
        # Override this method
        pass

    def write_ticker_json(self, data, pair):
        with open("WebInterface/tickers/" + self.EXCHANGE + "-" + pair + ".json", 'w+') as writeFile:
            writeFile.write(json.dumps(data))
            writeFile.close()


# ----------------------------------------- #
#               BINANCE AGENT               #
# ----------------------------------------- #
class BinanceAgent(CryptoAgent):
    
    # Define a logger
    logger = logging.getLogger(__name__)

    def __init__(self, exchange, currency_pairs):

        # Call superclass constructor
        super().__init__(exchange, currency_pairs)

        # Generate the wss url
        # individual_feed_url = "wss://stream.binance.com:9443/ws/" + currencyPair + "@ticker"
        # all_tickers_feed_url = "wss://stream.binance.com:9443/ws/!ticker@arr"

        # Define feed wss url
        self.feed_url = "wss://stream.binance.com:9443/stream?streams="

        # For every currency pair
        for currency_pair in self.CURRENCY_PAIRS:

            # Remove the dash from currency pair for url
            currency_pair = currency_pair.replace("-", "")

            # Make sure it's lower case
            currency_pair = currency_pair.lower()

            # Add pair to url
            self.feed_url += currency_pair + "@ticker/"

        # Remove trailing "/"
        self.feed_url = self.feed_url[:-1]

    # Defines the running functionality of the agent
    async def run(self):

        try:

            # Define the connection request
            request = HTTPRequest(self.feed_url, ssl_options=SSL_CONTEXT)

            # Connect websocket
            binance_websocket = await websocket_connect(request)

            # Send subscription msg
            # await binance_websocket.write_message("Hello World!")

            # Log start to file
            self.logger.info("Started listening..")

            # Loop until inactive is flagged
            while self.active:

                # Try to receive message but listen for timeout
                try:

                    # Receive messages with 30 sec timeout
                    msg = await asyncio.wait_for(binance_websocket.read_message(), timeout=30)

                # No data in 30 seconds, reset connection
                except asyncio.TimeoutError:
                    # Disconnect
                    self.active = False
                    break

                # Got message
                else:
                    # Handle the message
                    await self.handle_message(msg)

            # Log stop message
            self.logger.info("Agent stopped.")

        # Catch connection closed exceptions
        except WebSocketClosedError as ex:
            self.logger.warning(f"Websocket disconnected: {str(ex)}")
            self.logger.warning(str(ex))

        except asyncio.CancelledError as ex:
            raise ex

        # Catch exceptions and log to file
        except Exception as ex:
            self.logger.error("{}: {}".format(str(type(ex)), str(ex)))
            raise ex

        await asyncio.sleep(5)

    # Handles message received via socket
    async def handle_message(self, msg):

        try:
            msg = json.loads(msg)
        except ValueError:
            self.logger.error("Invalid json response recieved: ")
            self.logger.error(str(msg))
            return False

        # Must have stream name and data entry
        if Safe.keysInDict(msg, ["stream", "data"]):

            # Get the first half of channel name (currencyPair)
            currency_pair = msg["stream"].split("@")[0]

            # Get all the DATAAAA
            msg_data = msg["data"]

            # Calculate weight avg price based on amount and price of split in buy/sell orders
            price = ((float(msg_data['a']) * float(msg_data['A'])) + (float(msg_data['b']) * float(msg_data['B']))) / (float(msg_data['A']) + float(msg_data['B']))

            # Create db entry
            tickerDbEntry = {
                'time': time.time(),
                'price': price,
                'best_ask': float(msg_data['a']),
                'best_bid': float(msg_data['b']),
                'volume_24h': float(msg_data['q']),
            }
            
            # MATCH currency pair with local currency pairs stripped without "-"
            for pair in self.CURRENCY_PAIRS:
                
                # If pair is equal to currencyPair without "-"
                if pair.replace("-", "") == currency_pair.upper():
                    
                    # Write ticker data to JSON file for quick access
                    # self.write_ticker_json(tickerDbEntry, pair)
                    
                    # Add data to mongo db
                    await self.db_helper.add_price_entry(tickerDbEntry, pair)
                                 
                    # Log to console
                    self.logger.info(pair + " - {}".format(price))
                    return True
                
            # Log to file log
            self.logger.error("Currency pair not found: " + str(pair))
            return False
                    
        else:
            # Log to file log
            self.logger.error("Stream and data fields not in socket stream")
            return False


# ----------------------------------------- #
#              COINBASE AGENT               #
# ----------------------------------------- #
class CoinbaseAgent(CryptoAgent):
    
    # Define a logger
    logger = logging.getLogger(__name__)
    
    # Constructor
    def __init__(self, exchange, currency_pairs):

        # Call superclass constructor
        super().__init__(exchange, currency_pairs)

        # Define feed url
        self.feed_url = "wss://ws-feed.pro.coinbase.com"

    # Starts connection and active listening forever
    #
    async def run(self):

        # Catch connection exceptions
        try:

            # Define a request to initiate the websocket
            req = HTTPRequest(self.feed_url, ssl_options=SSL_CONTEXT)

            # Initiate websocket
            gdax_websocket = await websocket_connect(req)

            # Subscribe msg for GDAX
            subscribe_msg = {
                "type": "subscribe",
                "product_ids": self.CURRENCY_PAIRS,
                "channels": ["ticker"]
            }

            # Send subscribe message
            await gdax_websocket.write_message(json.dumps(subscribe_msg))

            # Infinite loop while active
            while self.active:

                # For timeout errors
                try:
                    # Receive a message and handle it
                    msg = await asyncio.wait_for(gdax_websocket.read_message(), timeout=30)

                # No data in 20 sec, check connection
                except asyncio.TimeoutError:
                    self.active = False
                    break

                # Got message
                else:
                    # Handle message
                    await self.handle_message(msg)

            # Log stop message
            self.logger.info("Agent successfully stopped.")

        # Catch connection closed exceptions
        except WebSocketClosedError as ex:
            self.logger.warning(f"Websocket disconnected: {str(ex)}")

        except asyncio.CancelledError as ex:
            raise ex

        # Catch exceptions and log to file
        except Exception as ex:
            self.logger.error("{}: {}".format(str(type(ex)), str(ex)))
            raise ex

        await asyncio.sleep(5)

    ################################################
    # Override websocket client methods for events #
    ################################################
    # Websocket message handling function
    #
    # PARAMETERS:
    #   msg: <string> - raw incoming websocket text message 
    #
    async def handle_message(self, msg):

        try:
            # Parse json response
            msgObject = json.loads(msg)

        except ValueError:
            self.logger.error("Invalid json response recieved: {}".format(str(msg)))
            return

        # Make sure message is proper and as expected
        if Safe.keysInDict(msgObject, ['type']):
            
            # Only store ticker messages
            if msgObject['type'] == 'ticker':

                # Guaranteed keys sure everything else is in there
                if Safe.keysInDict(msgObject, ['price', 'volume_24h', 'low_24h', 'high_24h',
                                               'product_id', 'best_bid', 'best_ask']):
            
                    # Get the currency pair
                    currency_pair = msgObject['product_id']
            
                    # Create db entry
                    ticker_db_entry = {
                        'time': time.time(),
                        'price': msgObject['price'],
                        'best_ask': msgObject['best_ask'],
                        'best_bid': msgObject['best_bid'],
                        'volume_24h': msgObject['volume_24h'],
                    }
                    
                    # Write ticker to JSON file for quick easy access
                    # self.write_ticker_json(ticker_db_entry, currency_pair)

                    # Get mongo helper for defined product id and add price entry
                    await self.db_helper.add_price_entry(ticker_db_entry, currency_pair)
                    
                    # Log message
                    self.logger.info(msgObject['product_id'] + ": {}".format(ticker_db_entry['price']))

            else:
                self.logger.info("Ignoring non-ticker message: " + str(msgObject))
                
        else:
            self.logger.error("Message type unknown")

# End of CoinbaseAgent class definition


class KucoinAgent(CryptoAgent):

    # Get logging instance for class
    logger = logging.getLogger(__name__)

    def __init__(self, exchange, currency_pairs):
        """Creates an instance of KuCoin agent.
        
        :param currency_pairs: Define the currency pairs to fetch info for.
        """

        # Call the superclass construction
        super().__init__(exchange, currency_pairs)

        # Define kucoin feed url
        self.subscribe_url = "https://api.kucoin.com/api/v1/bullet-public"

        # Generate the currency pairs topic string
        self.currency_pairs_topic = ""
        for c_pair in self.CURRENCY_PAIRS:
            self.currency_pairs_topic += f"{c_pair},"
        self.currency_pairs_topic = self.currency_pairs_topic[:-1]

    # Starts connection and active listening forever
    async def run(self):

        # Catch connection exceptions
        try:

            self.logger.info("Connecting...")

            # Get public api token
            client = AsyncHTTPClient()
            entry_response = await client.fetch(self.subscribe_url, method="POST", allow_nonstandard_methods=True)
            entry_json = json.loads(entry_response.body)

            self.logger.info(f"Recieved subscribe response: {entry_json}")

            # Savagely get the expected endpoint and token values (KeyError may be raised)
            endpoint_url = entry_json['data']['instanceServers'][0]['endpoint']
            ping_interval = entry_json['data']['instanceServers'][0]['pingInterval']
            ping_timeout = entry_json['data']['instanceServers'][0]['pingTimeout']
            token = entry_json['data']['token']

            # Construct the websocket url
            ws_url = f"{endpoint_url}?token={token}&connectId={str(uuid.uuid4())}&acceptUserMessage=true"

            # Define websocket connection request
            ws_request = HTTPRequest(ws_url)

            self.logger.info("Connecting to websocket feed...")

            # Initiate websocket
            kucoin_websocket = await websocket_connect(ws_request)

            # Get connection msg with unique id
            connect_msg_raw = await asyncio.wait_for(kucoin_websocket.read_message(), 10)
            connect_msg = json.loads(connect_msg_raw)
            client_id = connect_msg['id']

            self.logger.info(f"Connected with id: {client_id}")

            # Subscribe msg for KuCoin
            subscribe_msg = {
                "id": str(uuid.uuid4()),
                "type": "subscribe",
                "topic": f"/market/snapshot:{self.currency_pairs_topic}",
                "privateChannel": False,
                "response": True
            }

            # Define ping function
            async def ping():
                await kucoin_websocket.write_message(json.dumps({
                    "id": str(uuid.uuid4()),
                    "type": "ping",
                }))

                self.logger.debug("Sending ping...")
                pong = await asyncio.wait_for(kucoin_websocket.read_message(), timeout=(ping_timeout // 1000))
                await self.handle_message(pong)


            # Send subscribe message
            await kucoin_websocket.write_message(json.dumps(subscribe_msg))

            self.logger.debug(f"Sent subscription message: {subscribe_msg}")

            subscribe_response = await kucoin_websocket.read_message()
            self.logger.debug(f"Recieved subscribe response: {subscribe_response}") 
            
            # Infinite loop while active
            while self.active:

                try:
                    await ping()

                except asyncio.TimeoutError:
                    self.logger.warning("Recieved no ping response. Closing connection...")
                    self.active = False
                    break

                # For timeout errors
                try:
                    # Receive a message and handle it
                    msg = await asyncio.wait_for(kucoin_websocket.read_message(), timeout=ping_interval // 1000)

                    # Got message
                    if msg:
                        # Handle message
                        self.logger.debug(f"Handling msg: {msg}")
                        await self.handle_message(msg)

                    else:
                        self.logger.debug("Recieved empty message...")
                
                # No data in 50 sec, check connection
                except asyncio.TimeoutError:
                    pass

                if kucoin_websocket.close_code:
                    self.logger.warning(f"Closing Connection: Code ({kucoin_websocket.close_code}) - Reason: {kucoin_websocket.close_reason}")
                    kucoin_websocket.close()
                    self.active = False
                    break

            # Log stop message
            self.logger.info("Agent successfully stopped.")

        # Catch connection closed exceptions
        except WebSocketClosedError as ex:
            self.logger.warning("Websocket disconnected..")
            self.logger.warning(str(ex))

        except asyncio.CancelledError as ex:
            raise ex

        except KeyError as ex:
            self.logger.warning(f"Attribute error: {str(ex)}")

        # Catch exceptions and log to file
        # except Exception as ex:
        #     self.logger.error("{}: {}".format(str(type(ex)), str(ex)))
        #     raise ex

        await asyncio.sleep(5)

    ################################################
    # Override websocket client methods for events #
    ################################################
    # Websocket message handling function
    #
    # PARAMETERS:
    #   msg: <string> - raw incoming websocket text message
    #
    async def handle_message(self, msg: str):

        try:
            # Parse json response
            msg_object = json.loads(msg)

        except (ValueError, json.JSONDecodeError):
            self.logger.error("Invalid json response recieved: {}".format(str(msg)))
            return

        # Make sure message has type
        if 'type' not in msg_object:
            self.logger.error("Unknown message includes no type!")
            return

        # Handle pong messages
        if msg_object['type'] == 'pong':
            self.logger.debug('Recieved PONG response')
            return

        # Make sure message is proper and as expected
        if not Safe.keysInDict(msg_object, ['type', 'topic', 'subject', 'data']):
            self.logger.error(f"Message type unknown: {msg}")
            return

        if 'data' not in msg_object['data']:
            self.logger.error("Message does not include data within data.")

        # Only store ticker snapshot messages
        if msg_object['type'] != 'message':
            self.logger.warning(f"Ignoring non-ticker message: {str(msg_object)}")
            return

        # Guaranteed keys sure everything else is in there
        if not Safe.keysInDict(msg_object['data']['data'], ['symbol', 'datetime', 'lastTradedPrice',
                                    'buy', 'sell', 'vol']):
            self.logger.warning('Message does not include all expected data fields.')
            return

        # Get the currency pair
        currency_pair = msg_object['data']['data']['symbol']

        # Create db entry
        ticker_db_entry = {
            'time': time.time(),
            'price': msg_object['data']['data']['lastTradedPrice'],
            'best_ask': msg_object['data']['data']['buy'],
            'best_bid': msg_object['data']['data']['sell'],
            'volume_24h': msg_object['data']['data']['vol'],
        }

        # Get mongo helper for defined product id and add price entry
        await self.db_helper.add_price_entry(ticker_db_entry, currency_pair)

        # Log message
        self.logger.info(f"{currency_pair}: {ticker_db_entry['price']}")

# End of KuCoinAgent class definition
