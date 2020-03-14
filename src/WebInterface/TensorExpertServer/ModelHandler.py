
from Datasets.Dataset import Dataset
from Datasets.DatasetManager import DatasetManager
from Models.ModelManager import ModelManager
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
class ModelHandler(AuthenticatedRequestHandler):

    #
    # Constructor from AuthenticatedRequestHandler
    #
    def constructor(self, kwargs):

        # Define logger instance
        self.LOGGER = Logger("DataHandler")

        # Define the crypto analytics helper for data
        # self.cryptoAnalytics = CryptoAnalytics()
        if 'ModelManager' in kwargs:
            self.modelManager = kwargs['ModelManager']
        else:
            self.LOGGER.log("ModelManager not supplied")
            self.modelManager = ModelManager()

        self.modelManager.loadModels()

    #
    # Handler for GET functions to serve database data
    #
    async def get(self, query=None):

        # LOGGING
        self.LOGGER.log("DataHandler GET: {}".format(self.request.uri))

        # Authenticate user and get username
        username = await self.authenticateToken()

        # Data request for models listing
        if self.request.uri == "/data/models":

            # Load models
            self.modelManager.loadModels()

            # Send modelDetails summaries from modelDetails manager
            self.write(json.dumps(self.modelManager.getModelSummaries()))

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

            # Create a modelDetails
            if self.request.uri[0:19] == "/data/models/create":

                # Parse the incoming data
                data = json.loads(self.request.body.decode("utf-8"))

                # Add username to data as author and current time as date
                data['author'] = username
                data['date'] = time.time()

                # Create a modelDetails manager instance and a modelDetails from it
                success = self.modelManager.generateModel(data)

                # Send successful result
                self.sendSuccess(success)

            # Create a modelDetails
            elif self.request.uri[0:19] == "/data/models/update":

                # Parse the incoming data
                data = json.loads(self.request.body.decode("utf-8"))

                # Add username to data as author
                data['author'] = username
                data['date'] = time.time()

                # Create a modelDetails manager instance and a modelDetails from it
                success = self.modelManager.updateModel(data)

                # Send successful result
                self.sendSuccess(success)

            # Delete models
            elif self.request.uri[0:19] == "/data/models/delete":

                # Parse the incoming data
                data = json.loads(self.request.body.decode("utf-8"))

                # Make sure all expected values supplied
                if 'selection' in data:

                    errors = []

                    # For each id supplied, try to delete it
                    for modelID in data['selection']:
                        if not self.modelManager.deleteModel(modelID):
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
