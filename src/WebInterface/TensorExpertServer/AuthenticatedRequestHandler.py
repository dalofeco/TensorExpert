import tornado
from tornado.web import RequestHandler
from Authenticator.Authenticator import Authenticator
from utils.Logger import Logger
import json
import abc


#
# Base class for the authenticated request handlers. Provides
#   the built-in authenticateToken function to authenticate
#   sessions and identify users, including other handler functions
#
class AuthenticatedRequestHandler(RequestHandler, abc.ABC):

    #
    # Custom initialization function from tornado. RequestHandler superclass __init__
    #
    def initialize(self, **kwargs):

        # Define an authenticator and account manager as class variables
        self.authenticator = Authenticator()

        # Define a logger instance
        self.LOGGER = Logger("AuthenticatedRequestHandler")

        # Call subclass constructor
        self.constructor(kwargs)

    #
    # Overrideable constructor for subclass init
    #
    @abc.abstractmethod
    def constructor(self, kwargs):
        pass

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

        # Clear cookies if they failed to authenticate
        if not authenticated:
            self.clear_cookie("auth-token")
            self.clear_cookie("client-id")

        return authenticated

    #
    # Redirects via JSON object for async js
    #
    #   Parameters:
    #       url: <string> - url to redirect to inside json
    #
    def redirectJSON(self, url):

        # Write the stringified JSON object w/url
        self.write(json.dumps({"redirect_url": url}))
        return

        #

    # Write message via JSON
    #
    #   Parameters:
    #       message: <json serializable> - message to in JSON obj
    #
    def sendMessage(self, message):

        # Set header type to JSON
        self.set_header('Content-Type', 'application/json')

        # Write out the message
        self.write(json.dumps({"message": message}))
        return

    #
    # Write success msg via JSON
    #
    #   Parameters
    #       success: <boolean> - success boolean
    #
    def sendSuccess(self, success=True):

        # Set header type to JSON
        self.set_header('Content-Type', 'application/json')

        # Write out msg
        self.write(json.dumps({"success": success}))
        return

    #
    # Write err message via JSON
    #
    #   Parameters:
    #       errMessage: <string> - err msg to send in JSON
    #
    def sendError(self, errMessage):

        # Log error
        self.LOGGER.logError(errMessage)

        # Set header type to JSON
        self.set_header('Content-Type', 'application/json')

        # Write out the error msg
        self.write(json.dumps({"error": errMessage}))
