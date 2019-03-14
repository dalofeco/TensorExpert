'''
Agent.py by Dalofeco

Declares an Agent base class with asynchronous abstract functionalty
for subclassing and overriding by CryptoAgent and MediaAgents.

'''

import abc
import asyncio
from utils.Logger import Logger
from utils import Safe


# ---------------------------------------- #
#             Agent Base Class             #
# ---------------------------------------- #
class Agent(abc.ABC):

    def __init__(self):

        # Active is false
        self.active = False

        # Define status
        self.status = "Active"

        # Define a logger
        self.LOGGER = Logger("Agent")

        # Define feed url placeholder
        self.feed_url = ""

    # Async function to start agents
    async def start(self):

        # Log to file
        self.LOGGER.log("Connecting to: " + self.feed_url)

        # Infinite loop
        while True:

            try:

                # Set as active
                self.active = True

                # Run agent and wait for stopping
                await self.run()

            except RuntimeError as e:
                self.LOGGER.logError("Runtime Error on Agent.start()")
                self.LOGGER.logError("{}: {}".format(str(type(e)), str(e)))

            except Exception as e:
                self.LOGGER.logError("UNKNOWN Error on Agent.start()")
                self.LOGGER.logError("{}: {}".format(str(type(e)), str(e)))

            # Gracefully sleep 10 seconds on disconnect or error
            await asyncio.sleep(10)

    # Run function defines agent running behavior
    @abc.abstractmethod
    async def run(self):
        # Override this method in subclasses
        pass

    # Changes class variable to stop loop
    def stop(self):

        # Can override
        self.active = False

    #
    # Asynchronous function that periodically restarts the service to avoid timeouts
    #
    #   Parameters
    #       hours: <int> - num of hours to keep service running before restart
    #
    async def periodicRestart(self, hours):

        # Loop infinitely
        while True:
            # Sleep defined hours (in seconds), then stop
            await asyncio.sleep(60 * 60 * hours)
            self.stop()

            # Wait 5 seconds, and start agent
            await asyncio.sleep(5)
            await self.start()