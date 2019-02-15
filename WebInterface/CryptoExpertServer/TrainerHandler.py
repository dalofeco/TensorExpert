from WebInterface.CryptoExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
from utils.Logger import Logger
from Trainer.Trainer import DNNTrainer


#
# TrainerHandler class handles training sessions
#
class TrainerHandler(AuthenticatedRequestHandler):

    #
    # Constructor from superclass
    #
    def constructor(self):

        # Define logger
        self.LOGGER = Logger("TrainerHandler")

        # Define trainer class
        self.trainer = DNNTrainer(1.0)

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

            else:

                self.LOGGER.log("404:", self.request.uri)
                self.write("404")
                return

