from WebInterface.CryptoExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
from Accounts.AccountManager import AccountManager
from utils.Logger import Logger
from utils import Safe

import json

from WebInterface.CryptoExpertServer.AppHandler import APP_ENTRYPOINT


#
# LoginHandler class for handling login requests
#   and issuing authentication tokens
#
class LoginHandler(AuthenticatedRequestHandler):
    # Define keys expected for registration JSON post request
    EXPECTED_REGISTRATION_KEYS = ["username", "password", "name", "lastName", "email", "walletName"]

    # Constructor from AuthenticatedRequestHandler
    def constructor(self, kwargs):

        # Define logger
        self.LOGGER = Logger("LoginHandler")

        if 'AccountManager' in kwargs:
            self.accountManager = kwargs['AccountManager']
        else:
            self.LOGGER.log("Account manager not supplied")
            self.accountManager = AccountManager()

    # Handle POST requests
    async def post(self):

        # Log request
        self.LOGGER.log("POST: {}".format(self.request.uri))

        print(self.request.body.decode("utf-8"))

        # Handle registration requests
        if self.request.uri[0:9] == "/register":

            # Parse the incoming data
            data = json.loads(self.request.body.decode("utf-8"))

            # Log data received
            self.LOGGER.log("Received register POST request data: {}".format(data))

            # Make sure all expected keys are specified in data
            if Safe.keysInDict(data, self.EXPECTED_REGISTRATION_KEYS):

                # Define account data
                accountData = {
                    "name": data['name'],
                    "lastName": data['lastName'],
                    "username": data['username'],
                    "email": data['email'],
                }

                # Try to create the new account
                if await self.accountManager.createNewAccount(accountData):

                    # Define credentials object
                    credentials = {'username': data['username'],
                                   'password': data['password']}

                    # Register credentials with authenticator
                    clientID = await self.authenticator.registerCredentials(credentials)

                    # Make sure successful
                    if clientID:

                        # Redirect to login if successful
                        self.redirectJSON("/login")
                        return

                    else:
                        msg = "Created account but couldn't register credentials... Uh-oh"
                        self.LOGGER.log(str(msg))
                        self.sendError(msg)

                else:
                    self.sendError("Username or email is already taken.")
                    return

            # Redirect to register via JSON if registration failed
            self.sendError("All fields are mandatory. Make sure you have them all correctly filled.")
            return

        # Handle login requests
        elif self.request.uri[0:6] == "/login":

            # Parse incoming request body
            data = json.loads(self.request.body.decode("utf-8"))

            # Make sure expected values are present
            if Safe.keysInDict(data, ['username', 'password']):

                # Define credentials obj
                credentials = {'username': data['username'],
                               'password': data['password']}

                # Attempt to authenticate the user
                authToken, clientID = await self.authenticator.authenticateCredentials(credentials)

                # Make sure successfully authenticated
                if clientID and authToken:
                    # Set secure cookies for authentication
                    self.set_secure_cookie("client-id", clientID)
                    self.set_secure_cookie("auth-token", authToken)

                    # Redirect to index page on succesful login
                    self.redirectJSON("/")
                    return

            # If login failed, redirect to login with fail msg
            self.sendError("Login failed!")
            return

    # Handle GET requests
    async def get(self):

        self.LOGGER.log("GET: {}".format(self.request.uri))

        # Define auth app urls
        auth_app_urls = ["/login", "/register"]

        # Handle login requests
        if self.request.uri in auth_app_urls:

            # Send index.html app page
            self.render(APP_ENTRYPOINT)
            return

        # Handle log out requests
        elif self.request.uri[0:7] == "/logout":

            # Attempt authentication by token
            if await self.authenticateToken():

                client_id = self.get_secure_cookie("client-id")

                if client_id:
                    # Deauth token for future use
                    await self.authenticator.deauthToken(client_id.decode())

            else:
                print("Not authenticated for logout...")

            # Clear user cookie
            self.clear_cookie("auth-token")
            self.clear_cookie("client-id")

        # Handle auth state checks
        elif self.request.uri[0:5] == "/auth":

            # Determine if authenticated
            if await self.authenticateToken():

                # Send auth state
                self.write(json.dumps({'auth': True}))

            # Failed to authenticate token
            else:
                # Send false auth result
                self.write(json.dumps({'auth': False}))

            return

        # Redirect to index page
        self.redirectJSON("/")
        return

