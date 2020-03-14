'''
Agent.py by Dalofeco

Declares an Agent base class with asynchronous abstract functionalty
for subclassing and overriding by CryptoAgent and MediaAgents.

'''

import abc
import asyncio
import logging
from Constants.Exceptions import RSSMediaAgentException


# ---------------------------------------- #
#             Agent Base Class             #
# ---------------------------------------- #
class Agent(abc.ABC):

    def __init__(self):

        # Active is false
        self.active = False

        # Shutdown options
        self.shutdown = False

        # Define status
        self.status = "Active"

        # Define a logger
        self.logger = logging.getLogger(__name__)

        # Define feed url placeholder
        self.feed_url = ""

    # Async function to start agents
    async def start(self):

        # Log to file
        self.logger.info("Connecting to: " + self.feed_url)

        # 'Infinite' loop until shutdown
        while not self.shutdown:

            try:

                # Set as active
                self.active = True

                # Run agent and wait for stopping
                await self.run()

                # Gracefully sleep 10 seconds on disconnect
                await asyncio.sleep(10)

            except RSSMediaAgentException as e:

                # Make inactive
                self.active = False

                # Log error and sleep 1 min
                self.logger.error(e)
                self.logger.error("Caught exception, sleeping for 1 min before restart")
                await asyncio.sleep(60)

            except asyncio.CancelledError:
                self.logger.warning("Cancelled task... Shutting down...")
                return

            except Exception as e:
                self.active = False
                self.logger.error("Critical! Unknown exception on agent! Sleeping for 2 minutes.")
                self.logger.exception(e)
                await asyncio.sleep(120)

    # Run function defines agent running behavior
    @abc.abstractmethod
    async def run(self):
        # Override this method in subclasses
        pass

    # Changes class variable to stop loop
    def stop(self):

        # Can override
        self.shutdown = True

    #
    # Asynchronous function that periodically restarts the service to avoid timeouts
    #
    #   Parameters
    #       hours: <int> - num of hours to keep service running before restart
    #
    async def periodic_restart(self, hours):

        # Loop infinitely
        while True:
            # Sleep defined hours (in seconds), then stop
            await asyncio.sleep(60 * 60 * hours)
            self.stop()

            # Wait 5 seconds, and start agent
            await asyncio.sleep(5)
            await self.start()