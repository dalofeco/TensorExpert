from tornado.web import RequestHandler
from utils.Logger import Logger


APP_ENTRYPOINT = "../index.html"

#
# AppHandler class that handles requests for frontend app
#
class AppHandler(RequestHandler):

    #
    # Custom RequestHandler initialization hook for subclasses from superclass
    #
    def initialize(self):

        # Define base path for html files
        self.LOGGER = Logger("AppHandler")

    #
    # Define get function for handling requests
    #
    #   Parameters
    #       query: <string> - query string
    #
    async def get(self):

        # Logging
        self.LOGGER.log("GET: {}".format(self.request.uri))

        # Define valid app urls
        valid_app_urls = ["/", "/dashboard", "/models", "/datasets", "/trainers"]

        # Send app html if url in defined valid app urls
        if self.request.uri in valid_app_urls:

            # Send index.html file
            self.render(APP_ENTRYPOINT)

        # Else, GET is not recognized
        else:
            self.LOGGER.log("Invalid app request: {}".format(self.request.uri))
            self.write("404")
