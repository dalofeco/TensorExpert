from Agents.CryptoAgent import GDAXAgent
from Agents.CryptoAgent import BinanceAgent
from Agents.MediaAgent import RSSMediaAgent
from Constants.Exchanges import Exchanges
from Constants.MediaSources import MediaSources
from utils.Logger import Logger
from utils import Safe
import asyncio
import logging

logging.getLogger("asyncio").setLevel(logging.DEBUG)

class AgentManager:
    
    #
    # Construction function creating agents for each 
    # information source specified
    #
    #   Parameters:
    #       exchanges: [<string>] - exchanges to fetch from
    #       mediaSources: [<string>] - media sources to fetch from
    #
    def __init__(self, exchanges, mediaSources):

        # Initialize logger
        self.LOGGER = Logger("AgentManager")

        # init empty agents assoc array
        self.agents = {}
        
        # if exchanges are accepted
        if exchanges:
            if not Safe.keysInDict(Exchanges, exchanges):
                raise Exception("Unaccepted exchange passed to AgentManager")

            # Include all acceptable exchanges
            for exchange in exchanges:

                # GDAX support
                if exchange == Exchanges['GDAX']['name']:
                    self.agents[exchange] = GDAXAgent(exchange, Exchanges[exchange]["currencyPairs"])

                # BINANCE support
                elif exchange == Exchanges['BINANCE']['name']:
                    self.agents[exchange] = BinanceAgent(exchange, Exchanges[exchange]["currencyPairs"])

                # Unsupported exchange
                else:
                    self.LOGGER.logError("Unacceptable exchange passed Safe.keysInDict check.")

        # if media source accepted
        if mediaSources:
            if not Safe.keysInDict(MediaSources['RSS'], mediaSources):
                self.LOGGER.logError("Unaccepted media source passed to AgentManager")
                return

            # For each valid RSS source supplied
            for source in mediaSources:

                # Add agent with source name
                self.agents[source] = RSSMediaAgent(source)

    #
    # Starts all agents 
    #
    def start(self):
        
        # Define empty tasks array
        tasks = []

        # Iterate through agents
        for name, agent in self.agents.items():

            # And create an async task for starting agent
            tasks.append(asyncio.ensure_future(agent.start()))

        return tasks

    #
    # Stops all agents
    #
    def stop(self):
        for name, agent in self.agents.items():
            agent.stop()

    #
    # Gets the active status of a specified agent
    #
    #   Parameters:
    #       exchange: <string> - exchange for which agent to get status of
    #   Returns:
    #       agentStatus: {
    #           name: { status: <string>, active: <boolean }
    #        }
    #
    def getAgentStatus(self):
        
        # Assume false
        agentStatus = {}
        
        # Make sure exchange present in agents
        for name, agent in self.agents.items():
        
            # Check if agent is active
            agentStatus[name] = {
                'status': agent.status,
                'active': agent.active,
            }

        return agentStatus

