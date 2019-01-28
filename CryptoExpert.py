'''
CryptoExpert.py by Dalofeco

This file provides the main execution for the CryptoExpert system,
starting the AgentManager. UI is started separately for now.

'''

import tornado
from tornado.web import RequestHandler
import asyncio
import sys
import os
import keyboard
import time
import json


from Agents.AgentManager import AgentManager
from Constants.Exchanges import Exchanges
from Constants.MediaSources import MediaSources
from utils.Logger import Logger
from threading import Thread


class AgentManagerServer:

    # Constructor
    def __init__(self, port=8726):

        # Class variables definitions
        self.PORT = port
        self.BASE_PATH = os.getcwd() + "/WebInterface/"

        # Define logger
        self.LOGGER = Logger("AgentManagerServer")

        # Create an agent manager using supported exchanges and media sources
        self.agentManager = AgentManager(["GDAX", "BINANCE"], list(MediaSources['RSS'].keys()))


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
                    # (r'/(.*)', CryptoExpertServer.HTMLHandler),
                ], **options)

                # Define the class HTTP server with defined certificates for SSL
                self.http_server = tornado.httpserver.HTTPServer(application)
                # , ssl_options={
                #     "certfile": self.BASE_PATH + "/secure/ce.crt",
                #     "keyfile": self.BASE_PATH + "/secure/ce.key"
                # })
        except FileNotFoundError:
            print("Certificate data is missing. Check the documentation for more details.")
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

        try:

            # Get asyncio event loop
            loop = asyncio.get_event_loop()

            # Start agent manager
            self.agentManager.start()

            # Listen on defined port
            self.http_server.listen(self.PORT)

            # Log server listening message
            self.LOGGER.log("Starting to listen on port: {}".format(self.PORT))

            # Run current tornado io loop
            tornado.ioloop.IOLoop.current().start()

        except KeyboardInterrupt:

            # Gather and cancel all tasks
            asyncio.gather(*asyncio.Task.all_tasks()).cancel()

            # Stop and close the loop
            loop.stop()
            loop.close()

            # Close tornado loop
            tornado.ioloop.IOLoop.current().stop()


    class AgentHandler(RequestHandler):

        def initialize(self, getStatus):
            self.status = getStatus()

        def get(self):
            self.write(self.status)


if __name__ == '__main__':

    agentManagerServer = AgentManagerServer()
    agentManagerServer.start()


    

