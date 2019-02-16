
from Datasets.Dataset import Dataset
from Datasets.DatasetManager import DatasetManager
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
class DatasetHandler(AuthenticatedRequestHandler):

    #
    # Constructor from AuthenticatedRequestHandler
    #
    def constructor(self, kwargs):

        # Define the crypto analytics helper for data
        # self.cryptoAnalytics = CryptoAnalytics()

        # Get the dataset manager from kwargs
        if 'DatasetManager' in kwargs:
            self.datasetManager = kwargs['DatasetManager']
        else:
            self.LOGGER.log("Did not receive dataset manager, creating one...")
            self.datasetManager = DatasetManager()

        # Load datasets
        self.datasetManager.loadDatasets()

        # Define logger instance
        self.LOGGER = Logger("DatasetHandler")

    #
    # Handler for GET functions to serve database data
    #
    async def get(self, query=None):

        # LOGGING
        self.LOGGER.log("DatasetHandler GET: {}".format(self.request.uri))

        # Authenticate user and get username
        username = await self.authenticateToken()
        if username:

            # Data request for datasets listing
            if self.request.uri == "/data/datasets":

                # Load datasets
                self.datasetManager.loadDatasets()

                # Send dataset summaries from dataset manager
                self.write(json.dumps(self.datasetManager.getDatasetSummaries()))

            # Data request for dataset data
            elif self.request.uri[0:19] == "/data/datasets/data":

                # Get dataset id from query
                datasetID = self.request.uri[20:]

                # Get the data for a dataset from class dataset manager
                data = await self.datasetManager.getDatasetData(datasetID)

                if data:
                    self.write(json.dumps(data))
                else:
                    self.sendError("Could not get data for specified id: {}".format(query))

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
        self.LOGGER.log("DatasetHandler POST: {}".format(self.request.uri))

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

        else:
            self.LOGGER.log("Not authenticated for data POST")
            self.send_error(500)
