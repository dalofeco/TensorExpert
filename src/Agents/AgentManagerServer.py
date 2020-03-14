'''
AgentManagerServer.py by Dalofeco

This file provides the main execution for the TensorExpert system,
starting the AgentManager. UI is started separately for now.

'''
import sys

import tornado
from tornado.web import RequestHandler
from tornado.platform.asyncio import AsyncIOMainLoop
import asyncio
import os
import json


from Agents.AgentManager import AgentManager
from Constants.Exchanges import Exchanges
from Constants.MediaSources import MediaSources
import logging


class AgentManagerServer:

    # Define logger
    logger = logging.getLogger(__name__)

    # Constructor
    def __init__(self, port=8726):

        # Class variables definitions
        self.HOST = 'influxdb'
        self.PORT = port
        self.BASE_PATH = os.getcwd() + "/WebInterface/"

        # Create an agent manager using supported exchanges and media sources
        self.agentManager = AgentManager(["COINBASE", "BINANCE", "KUCOIN"], list(MediaSources['RSS'].keys()))

        try:
            # Open the cookie secret file
            with open(self.BASE_PATH + "secure/cookie-secret.json") as secretFile:

                # Load the cookie secret onto a variable
                secret = json.loads(secretFile.read())['cookie-secret']

                # Define options for the web application
                options = {
                    #"cookie_secret": secret,
                    "debug": True,
                }

                # Define tornado web application urls
                application = tornado.web.Application([

                    # Status handler
                    (r'/status', AgentManagerServer.AgentHandler, dict(getStatus=self.agentManager.getAgentStatus)),

                    # And a handler for all else (*WARNING: ONLY FOR NOW*)
                    # (r'/(.*)', TensorExpertServer.HTMLHandler),
                ], **options)

                # Define the class HTTP server with defined certificates for SSL
                self.http_server = tornado.httpserver.HTTPServer(application)
                # , ssl_options={
                #     "certfile": self.BASE_PATH + "/secure/ce.crt",
                #     "keyfile": self.BASE_PATH + "/secure/ce.key"
                # })
        except FileNotFoundError:
            self.logger.error("Certificate data is missing. Check the documentation for more details.")
            return

    # def startAgentManagerThread(self):
    #
    #     self.agent_loop = asyncio.new_event_loop()
    #     t = Thread(target=self.start_loop, args=(self.agent_loop,))
    #     t.start()
    #     self.agent_loop.call_soon_threadsafe(self.agentManager.start())
    #
    # def start_loop(self, loop):
    #     asyncio.set_event_loop(loop)
    #     loop.run_forever()

    def start(self):

        # Define event loop
        loop = asyncio.get_event_loop()

        # Start agent manager
        tasks = self.agentManager.start()

        # Listen on defined port
        self.http_server.listen(self.PORT)

        # Log server listening message
        self.logger.info("Starting to listen on port: {}".format(self.PORT))

        try:
            # Run current tornado io loop
            sys.exit(loop.run_forever().start())

        except KeyboardInterrupt:
            self.logger.warning("Caught keyboard interrupt... Stopping agents...")
            self.agentManager.stop()
            self.stop()

    @classmethod
    def stop(cls):

        # Get asyncio event loop
        loop = asyncio.get_event_loop()

        # Do not show `asyncio.CancelledError` exceptions during shutdown
        # (a lot of these may be generated, skip this if you prefer to see them)
        def shutdown_exception_handler(loop, context):
            if "exception" not in context \
                    or not isinstance(context["exception"], asyncio.CancelledError):
                loop.default_exception_handler(context)

        # Set exception handler to ignore asyncio CancelledError
        loop.set_exception_handler(shutdown_exception_handler)

        # Gather and cancel all tasks
        tasks = asyncio.gather(*asyncio.Task.all_tasks(loop=loop), loop=loop, return_exceptions=True)
        tasks.add_done_callback(lambda t: loop.stop())
        tasks.cancel()

        # Run forever to cancel all the tasks
        while not tasks.done() and not loop.is_closed():
            loop.run_forever()

    class AgentHandler(RequestHandler):

        def initialize(self, getStatus):
            self.status = getStatus()

        def get(self):
            self.write(self.status)



    

