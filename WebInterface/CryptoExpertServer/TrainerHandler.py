from Trainer import SequentialModelTrainer
from WebInterface.CryptoExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
from Trainer.TrainerManager import TrainerManager
from utils import Safe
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
    async def get(self):

        # LOGGING
        self.LOGGER.log("GET: {}".format(self.request.uri))

        # Attempt to authenticate user via cookie token
        username = await self.authenticateToken()

        # Make sure username is not None, and was successfully authenticated
        if username:

            # Data request for models listing
            if self.request.uri == "/data/trainers":

                # Load trainers
                self.trainerManager.loadTrainers()

                # Send modelDetails summaries from modelDetails manager
                self.write(json.dumps(self.trainerManager.getTrainerSummaries()))
            else:

                self.LOGGER.log("404:", self.request.uri)
                self.write("404")
                return

    #
    # POST handler
    #
    async def post(self):

        # LOGGING
        self.LOGGER.log("POST: {}".format(self.request.uri))

        # Attempt to authenticate user via cookie token
        username = await self.authenticateToken()

        # Make sure username is not None, and was successfully authenticated
        if username:

            # Create trainer option
            if self.request.uri == "/data/trainers/create":

                # Parse the incoming data
                details = json.loads(self.request.body.decode("utf-8"))

                # Make sure details supplied
                if not details:
                    self.sendError("Could not get details!")
                    return

                # Create trainer with specified details
                if self.trainerManager.createTrainer(details['trainer_id'], details):

                    # If successful, send success
                    self.sendSuccess()

                # If not send error msg
                else:
                    self.sendError("Could not create trainer!")
                    return

            # Delete trainer option
            elif self.request.uri == "/data/trainers/delete":

                # Parse incoming data
                details = json.loads(self.request.body.decode("utf-8"))

                # Make sure details supplied
                if not details:
                    self.sendError("Could not get details")
                    return

                # Check if trainer is in details
                if 'selection' not in details:
                    self.sendError("Must specify selection!")
                    return

                # Assume success in deleting all
                success = True

                # For each id selected
                for trainer_id in details['selection']:

                    # Try to delete it, send success if deleted
                    success = success and self.trainerManager.deleteTrainer(trainer_id)

                    if success:
                        self.sendSuccess()
                    else:
                        self.sendError("Unable to delete trainer for specified id!")

            # Request not recognized
            else:
                self.LOGGER.log("404: {}".format(self.request.uri))
                self.write("404")
                return
        else:
            self.sendError("Not authenticated.")
            return




