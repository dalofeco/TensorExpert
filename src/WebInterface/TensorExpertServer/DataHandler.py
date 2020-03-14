from Datasets.DatasetManager import DatasetManager
from Analytics.CryptoAnalytics import CryptoAnalytics
from WebInterface.TensorExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
from utils.Logger import Logger
from utils import Safe
import json
import time


#
# Handle GET requests for unprotected HTTP requests (usually HTML files)
# For handling files via HTTP requests
#
class DataHandler(AuthenticatedRequestHandler):

    #
    # Constructor from AuthenticatedRequestHandler
    #
    def constructor(self, kwargs):

        # Define the crypto analytics helper for data
        # self.cryptoAnalytics = CryptoAnalytics()
        #
        # # Get the dataset manager from kwargs
        # if 'DatasetManager' in kwargs:
        #     self.datasetManager = kwargs['DatasetManager']
        # else:
        #     self.LOGGER.log("Did not receive dataset manager, creating one...")
        #     self.datasetManager = DatasetManager()

        # Define logger instance
        self.LOGGER = Logger("DataHandler")

    #
    # Handler for GET functions to serve database data
    #
    async def get(self, query=None):

        # LOGGING
        self.LOGGER.log("DataHandler GET: {}".format(self.request.uri))

        # Authenticate user and get username
        username = await self.authenticateToken()
        if username:

            # If a data request for prices
            if self.request.uri[0:12] == "/data/prices":

                # Get query argument or default to GDAX
                exchange = self.get_query_argument("exchange", default="GDAX")
                currencyPair = self.get_query_argument("currencyPair", default="BTC-USD")

                # Define start/end times to last 12 hrs
                endTime = time.time()
                startTime = endTime - (60 * 60 * 12)

                # Define interval tuple
                interval = (startTime, endTime)

                # Define crypto analytics helper
                cryptoAnalytics = CryptoAnalytics(exchange)

                # Get prices from analytics helper
                prices = await cryptoAnalytics.getIntervalPrices(currencyPair, interval)
                media = await cryptoAnalytics.getIntervalMediaEntries(interval)

                # Log prices sent
                self.LOGGER.log(
                    "Sent {0} prices and {1} media for interval [{2}] in {3:.2f} seconds.".format(len(prices), len(media),
                                                                                                  interval,
                                                                                                  time.time() - endTime))

                # Define data schema to send as json
                data = {
                    'prices': prices,
                    'media': media
                }

                # Write out to client
                self.write(json.dumps(data))
                return

            else:
                # Write 404 not found
                self.write("404")
                return

        # Not authenticated
        else:
            self.LOGGER.log("Not authenticated for data request!")
            self.sendError("Not authenticated!")

    #
    # Handler for POST functions to modify database data
    #
    async def post(self):

        # LOGGING
        self.LOGGER.log("DataHandler POST: {}".format(self.request.uri))

        # Authenticate
        username = await self.authenticateToken()

        # If authenticated
        if username:

            # Create dataset
            if self.request.uri[0:21] == "/data/datasets/create":

                # Parse the incoming data
                data = json.loads(self.request.body.decode("utf-8"))

                # Create a dataset manager instance
                datasetManager = DatasetManager()
                if await datasetManager.generateDataset(data):

                    # Send success msg
                    self.sendSuccess()

                else:
                    self.sendError("Could not generate dataset!")

        else:
            self.LOGGER.log("Not authenticated for data POST")
            self.send_error(500)
