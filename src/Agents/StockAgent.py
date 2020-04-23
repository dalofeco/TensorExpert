"""
StockAgent.py by Dalofeco

Declares a StockAgent base class with asynchronous functionalty with connection
to a StockAgentInfluxDBHelper instance for communication with InfluxDB database.

Declarations for subclasses specific to providers are found in this file.

StockAgent
|-- IEXAgent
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

from Databases.InfluxDB.StockAgentInfluxDBHelper import StockAgentInfluxDBHelper
from Constants.StockProviders import Providers
from Agents.Agent import Agent
from utils import Safe

from typing import List

SSL_CONTEXT = ssl.SSLContext()
SSL_CONTEXT.check_hostname = False
SSL_CONTEXT.verify_mode = ssl.CERT_NONE


# ----------------------------------------- #
#          StockAgent Base Class           #
# ----------------------------------------- #
class StockAgent(Agent):

    def __init__(self, provider: str, symbols: List[str]):

        # Call superclass constructor
        super().__init__()

        # Initialize logger instance
        self.logger = logging.getLogger("StockAgent-{}".format(provider))

        # Make sure provider and symbols are acceptable
        if provider not in Providers.keys():
            raise Exception("Invalid exchange supplied to StockAgent")

        # For each currency pair, make sure they're acceptable
        for symbol in symbols:
            if symbol not in Providers[provider]['symbols']:
                raise Exception(f"Invalid symbol supplied: {symbol}")

        # Mongo helper for all currency pairs
        self.db_helper = StockAgentInfluxDBHelper(provider, symbols)

        # Save provider and symbols
        self.PROVIDER = provider
        self.SYMBOLS = symbols

    async def run(self):
        # Override this method
        pass


class IEXStockAgent(StockAgent):

    def __init__(self, provider: str, symbols: List[str]):

        # Call superclass constructor
        super().__init__(provider, symbols)

        self.feed_url = "https://ws-api.iextrading.com/1.0/tops?symbols="

        # Add all symbols to url param
        self.symbols_string = ""
        for symbol in symbols:
            self.symbols_string + - f"{symbol},"

        # Remove trailing comma and add to feed url
        self.symbols_string = self.symbols_string[:-1]
        self.feed_url += self.symbols_string

    async def run(self):

        try:

            # Define the connection request
            request = HTTPRequest(self.feed_url, ssl_options=SSL_CONTEXT)

            # Connect websocket
            iex_websocket = await websocket_connect(request)

            # Send subscription message
            iex_websocket.write_message(json.dumps({
                'type': 'subscribe',
                'data': self.symbols_string
            }))

            # Log start to file
            self.logger.info("Started listening..")

            # Loop until inactive is flagged
            while self.active:

                try:

                    msg = await asyncio.wait_for(iex_websocket.read_message(), 30)

                except asyncio.TimeoutError:
                    # Disconnect on timeout
                    self.active = False
                    break

                else:
                    await self.handle_message(msg)

            self.logger.info("Agent stopped.")

        except WebSocketClosedError as ex:
            self.logger.warning(f"Websocket disconnected: {str(ex)}")
            self.logger.warning(str(ex))

        except asyncio.CancelledError as ex:
            raise ex

        # Catch exceptions and log to file
        except Exception as ex:
            self.logger.error(f"{type(ex)}: {ex}")
            raise ex

        await asyncio.sleep(5)

    # Handles messages received via socket
    async def handle_message(self, msg):

        try:
            msg = json.loads(msg)
        except ValueError:
            self.logger.error("Invalid json response recieved: ")
            self.logger.error(str(msg))
            return False

        return
