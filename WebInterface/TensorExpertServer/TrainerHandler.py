import asyncio
import time

from Authenticator.Authenticator import Authenticator
from Trainer import SequentialModelTrainer
from WebInterface.TensorExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
from Trainer.TrainerManager import TrainerManager
from tornado.websocket import WebSocketHandler
import tornado
from utils.Logger import Logger
from utils import Safe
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

                # Add username to details as author
                details['author'] = username
                details['date'] = time.time()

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

            # Create trainer option
            elif self.request.uri == "/data/trainers/startTrainer":

                # Parse the incoming data
                details = json.loads(self.request.body.decode("utf-8"))

                # Make sure details supplied
                if not details:
                    self.sendError("Could not get startTrainer request details!")
                    return

                # Create trainer with specified details
                success = self.trainerManager.startTrainer(details['trainer_id'])

                if success:
                    self.sendSuccess()

                # If not send error msg
                else:
                    self.sendError("Could not start training!")
                    return

            # Request not recognized
            else:
                self.LOGGER.log("404: {}".format(self.request.uri))
                self.write("404")
                return
        else:
            self.sendError("Not authenticated.")
            return


class TrainerWebSocketHandler(WebSocketHandler):

    # Define subscription
    subscription = None
    username = None

    # Initialize socket handler
    def initialize(self, **kwargs):
        self.trainerManager = kwargs['TrainerManager']
        self.trainerManager.loadTrainers()
        self.authenticator = Authenticator()

    def check_origin(self, origin):
        return True

    #
    # On websocket open
    #
    async def open(self, *args, **kwargs):

        # Authenticate via token
        self.username = await self.authenticateToken()

        Logger.logStatic("Opened WebSocket connection with {}.".format(self.username),
                         "TrainerWebSocketHandler")

        # Close if not authenticated
        if not self.username:
            self.close(code=403, reason="Not authenticated.")
            return

    #
    # On websocket message received
    #
    async def on_message(self, message):

        # Make sure message is specified
        if message and self.username:

            # log msg
            Logger.logStatic("Received WebSocket subscribe message: {}.".format(message),
                             "TrainerWebSocketHandler")

            # Rename message
            trainer_id = message

            # Message must be client id for subscription
            if trainer_id in self.trainerManager.trainers:

                # Check if in subscriptions already to unsubscribe first
                if trainer_id == self.subscription:
                    self.trainerManager.unsubscribe(trainer_id)

                # Subscribe websocket connection to trainer
                logs = await self.trainerManager.subscribe(trainer_id, self)

                self.subscription = trainer_id


                # Log subscription success
                Logger.logStatic("User [{}] subscribed to [{}].".format(self.username, trainer_id),
                                 "TrainerWebSocketHandler")

            # Trainer id not found, close socket connection
            else:
                self.close(code=400, reason="Trainer ID not found.")
                print(self.trainerManager.trainers)
        else:
            raise Exception("Message not defined!")

    def on_close(self):
        Logger.logStatic("Closed socket connection | Code ({}) - Reason: \"{}\""
                         .format(self.close_code, self.close_reason), "TrainerHandler")

        # Unsubscribe
        self.trainerManager.unsubscribe(self.subscription)

        # Log unsubscription message
        Logger.logStatic("User [{}] unsubscribed from [{}].".format(self.username, self.subscription),
                         "TrainerWebSocketHandler")

        # Clear subscription
        self.subscription = None

    #
    # Authenticate a user using the defined authenticator and
    # the token in the clients' cookies.
    #
    # RETURNS:
    #   authenticated: <string> - username of authenticated user account
    #
    async def authenticateToken(self):

        # Initialize authenticated to False
        authenticated = False

        # Get the cookies with tornado's xhtml escaping
        cookieToken = self.get_secure_cookie("auth-token")
        cookieClientID = self.get_secure_cookie("client-id")

        # Make sure cookies were set
        if cookieToken and cookieClientID:

            # Get cookie token and client id
            cookieToken = tornado.escape.xhtml_escape(cookieToken)
            cookieClientID = tornado.escape.xhtml_escape(cookieClientID)

            # Decode byte strings if necessary
            if type(cookieToken) == bytes:
                cookieToken = cookieToken.decode()
            if type(cookieClientID) == bytes:
                cookieClientID = cookieClientID.decode()

            # Authenticate user with token
            username = await self.authenticator.authenticateToken(cookieToken, cookieClientID)

            # Make sure username is returned to validate authentication
            if username:
                authenticated = username


        return authenticated


