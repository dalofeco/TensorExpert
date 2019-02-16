
from Datasets.Dataset import Dataset
from Datasets.DatasetManager import DatasetManager
from Models.ModelManager import ModelManager
from Analytics.CryptoAnalytics import CryptoAnalytics
from WebInterface.CryptoExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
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
    def constructor(self):

        # Define the crypto analytics helper for data
        # self.cryptoAnalytics = CryptoAnalytics()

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
        elif self.request.uri == "/data/datasets":

            # Create a dataset manager
            datasetManager = DatasetManager()

            # Send dataset summaries from dataset manager
            self.write(json.dumps(datasetManager.getDatasetSummaries()))

        # Data request for dataset data
        elif self.request.uri[0:19] == "/data/datasets/data":

            # Get dataset id from query
            datasetID = self.request.uri[20:]

            # Define a dataset manager and get the data for a dataset
            datasetManager = DatasetManager()
            data = await datasetManager.getDatasetData(datasetID)

            if data:
                self.write(json.dumps(data))
            else:
                self.sendError("Could not get data for specified id: {}".format(query))

        # Data request for models listing
        elif self.request.uri == "/data/models":

            # Create a modelDetails manager
            modelManager = ModelManager()

            # Send modelDetails summaries from modelDetails manager
            self.write(json.dumps(modelManager.getModelSummaries()))

        # Data request for models listing
        elif self.request.uri == "/data/trainers":

            # Create a modelDetails manager
            trainerManager = TrainerManager()

            # Send modelDetails summaries from modelDetails manager
            self.write(json.dumps(trainerManager.getTrainerSummaries()))

        else:
            # Write 404 not found
            self.write("404")
            return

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

            # Delete a dataset
            elif self.request.uri[0:21] == "/data/datasets/delete":

                # Parse the incoming data
                data = json.loads(self.request.body.decode("utf-8"))

                # Make sure all expected values supplied
                if 'selection' in data:

                    # Create a dataset manager instance
                    datasetManager = DatasetManager()

                    # Define success for deletions
                    success = True

                    for dataset_id in data['selection']:
                        success = success and datasetManager.deleteDataset(dataset_id)

                    if success:
                        self.sendSuccess()
                    else:
                        self.sendError("Some datasets could not be deleted.")

                else:
                    self.LOGGER.log("Did not receive selection in request.")
                    self.sendError("Did not receive selection in request.")

            # Create a modelDetails
            elif self.request.uri[0:19] == "/data/models/create":

                # Parse the incoming data
                data = json.loads(self.request.body.decode("utf-8"))

                # Make sure all expected values supplied
                pass

                # Create a modelDetails manager instance and a modelDetails from it
                modelManager = ModelManager()
                success = modelManager.generateModel(data)

                # Send successful result
                self.sendSuccess(success)

            # Create a modelDetails
            elif self.request.uri[0:19] == "/data/models/update":

                # Parse the incoming data
                data = json.loads(self.request.body.decode("utf-8"))

                # Make sure all expected values supplied
                pass

                # Create a modelDetails manager instance and a modelDetails from it
                modelManager = ModelManager()
                success = modelManager.updateModel(data)

                # Send successful result
                self.sendSuccess(success)

            # Delete models
            elif self.request.uri[0:19] == "/data/models/delete":

                # Parse the incoming data
                data = json.loads(self.request.body.decode("utf-8"))

                # Make sure all expected values supplied
                if 'selection' in data:

                    # Create a modelDetails manager instance and a modelDetails from it
                    modelManager = ModelManager()

                    errors = []

                    # For each id supplied, try to delete it
                    for modelID in data['selection']:
                        if not modelManager.deleteModel(modelID):
                            errors.append(modelID)

                    if len(errors) > 0:
                        self.sendError("Could not delete models: {}".format(errors))

                    else:
                        # Send successful result
                        self.sendSuccess()

                else:
                    self.sendError("Must specify selection!")

        else:
            self.LOGGER.log("Not authenticated for data POST")
            self.send_error(500)
