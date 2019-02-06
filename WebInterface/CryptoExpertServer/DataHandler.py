from Datasets.DatasetManager import DatasetManager
from Models.ModelManager import ModelManager
from Analytics.CryptoAnalytics import CryptoAnalytics
from WebInterface.CryptoExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
from utils.Logger import Logger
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
    def constructor(self):

        # Define the crypto analytics helper for data
        # self.cryptoAnalytics = CryptoAnalyitics()

        # Define logger instance
        self.LOGGER = Logger("DataHandler")

    #
    # Handler for GET functions to server database data
    #
    def get(self):

        # LOGGING
        self.LOGGER.log("DataHandler GET: {}".format(self.request.uri))

        # Authenticate user and get username
        username = self.authenticateToken()

        # If a data request for prices
        if self.request.uri[0:12] == "/data/prices":

            # Get query arguemnt or default to GDAX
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
            prices = cryptoAnalytics.getIntervalPrices(currencyPair, interval)
            media = cryptoAnalytics.getIntervalMediaEntries(interval)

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

        # Data request for datasets listing
        elif self.request.uri[0:14] == "/data/datasets":

            # Create a dataset manager
            datasetManager = DatasetManager()

            # Send dataset summaries from dataset manager
            self.write(json.dumps(datasetManager.getDatasetSummaries()))

        elif self.request.uri[0:12] == "/data/models":

            # Create a model manager
            modelManager = ModelManager()

            # Send model sumarries from model manager
            self.write(json.dumps(modelManager.getModelSummaries()))

        else:
            # Write 404 not found
            self.write("404")
            return
