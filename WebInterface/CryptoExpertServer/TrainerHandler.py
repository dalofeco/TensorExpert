from WebInterface.CryptoExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
from Trainer.TrainerManager import TrainerManager
from utils.Logger import Logger
import json


#
# TrainerHandler class handles training sessions
#
class TrainerHandler(AuthenticatedRequestHandler):

    #
    # Constructor from superclass
    #
    def constructor(self, kwargs):

        # Define logger
        self.LOGGER = Logger("TrainerHandler")

        if 'TrainerManager' in kwargs:
            self.trainerManager = kwargs['TrainerManager']
        else:
            self.LOGGER.log("TrainerManager not supplied")
            self.trainerManager = TrainerManager()

    #
    # Handles an incoming Training related GET request and returns
    # the requested data in JSON format to the requestor
    #
    #   Parameters:
    #       authToken: <string> - with token value
    #       clientID: <string> - with id under which token is stored
    #   Returns:
    #       <JSON data>
    #
    async def get(self):

        # LOGGING
        self.LOGGER.log("GET: {}".format(self.request.uri))

        # Attempt to authenticate user via cookie token
        username = await self.authenticateToken()

        # Make sure username is not None, and was successfully authenticated
        if username:

            # Respond to training init request
            if self.request.uri == "/trainer/train":
                pass

            # Data request for models listing
            elif self.request.uri == "/data/trainers":

                # Send modelDetails summaries from modelDetails manager
                self.write(json.dumps(self.trainerManager.getTrainerSummaries()))

            else:

                self.LOGGER.log("404:", self.request.uri)
                self.write("404")
                return



