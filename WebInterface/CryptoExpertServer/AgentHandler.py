from WebInterface.CryptoExpertServer.AuthenticatedRequestHandler import AuthenticatedRequestHandler
from Agents.AgentManager import AgentManager
from utils.Logger import Logger
from tornado import httpclient


#
# Handle GET requests for unprotected HTTP requests (usually HTML files)
# For handling files via HTTP requests
#
class AgentHandler(AuthenticatedRequestHandler):

    #
    # Constructor from AuthenticatedRequestHandler
    #
    def constructor(self, kwargs):

        # Define logger instance
        self.LOGGER = Logger("AgentHandler")

        # Define URL for agent status queries
        self.STATUS_URL = "http://192.168.0.100:8726/status"

    #
    # Handler for GET functions to server database data
    #
    async def get(self):

        # LOGGING
        self.LOGGER.log("DataHandler GET: {}".format(self.request.uri))

        # Authenticate user and get username
        username = await self.authenticateToken()
        if username:

            # If a data request for prices
            if self.request.uri[0:14] == "/agents/status":

                httpClient = httpclient.AsyncHTTPClient()

                try:
                    # Fetch the status through async request to agent server
                    response = await httpClient.fetch(self.STATUS_URL)

                    # Verify proper response code and nonnull body
                    if response.code == 200 and response.body:

                        # Forward the status in body
                        self.write(response.body)
                    else:
                        self.sendError("Improper response received from agent!")

                except httpclient.HTTPError as e:
                    self.sendError("Could not connect to the agent manager!")
                    self.LOGGER.log("HTTP Client Error: " + str(e))

                except ConnectionRefusedError as e:
                    self.sendError("Could not connect to the agent manager!")
                    self.LOGGER.log("Connection Refused: Agents offline.")

                except Exception as e:
                    self.sendError("Could not connect to the agent manager!")
                    print("Error: " + str(e))

                finally:
                    httpClient.close()

        else:
            # Redirect to login
            self.redirectJSON("/login")
