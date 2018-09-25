from Agents.GDAXAgent import GDAXAgent
from Agents.BinanceAgent import BinanceAgent
from Agents.CoinDeskMediaAgent import CoinDeskMediaAgent
from Agents.CCNMediaAgent import CCNMediaAgent
from Databases.Exchanges import Exchanges
from Databases.MediaSources import MediaSources
from utils import Safe
import asyncio, websockets

class AgentManager():
    
    def __init__(self, exchanges, mediaSources):
        
        # init empty agents assoc array
        self.agents = {}
        
        # if exchanges are not accepted
        if (exchanges):
            if (not Safe.keysInDict(Exchanges, exchanges)):
                raise Exception("Unaccepted exchange passed to AgentManager")
                sys.exit()
            
            # GDAX Agent support
            if ("GDAX" in exchanges):
                self.agents['GDAX'] = GDAXAgent("GDAX", Exchanges["GDAX"]["currencyPairs"])

            # Binance Agent support
            if ("BINANCE" in exchanges):
                self.agents['BINANCE'] = BinanceAgent("BINANCE", Exchanges["BINANCE"]["currencyPairs"])
            
        # if media source not accepted
        if (mediaSources):
            if (not Safe.keysInDict(MediaSources, mediaSources)):
                raise Exception("Unaccepted media source passed to AgentManager")
                sys.exit()
                
            # Coindesk Agent support
            if ("COINDESK" in mediaSources):
                self.agents['COINDESK'] = CoinDeskMediaAgent("COINDESK")
                
            # CCN Agent support
            if ("CCN" in mediaSources):
                self.agents['CCN'] = CCNMediaAgent("CCN")
        
        
    # Starts all agents 
    #
    def start(self):
        
        # Define empty tasks array
        tasks = []

        # Iterate through agents
        for name, agent in self.agents.items():

            # And create an async task for starting agent
            tasks.append(asyncio.ensure_future(agent.start()))

        # Gets event loop and runs infinitely 
        loop = asyncio.get_event_loop()
        loop.run_until_complete(asyncio.gather(*tasks))
        
        
    # Gets the active status of a specified agent
    #
    # PARAMETER:
    #   exchange: <string> - exchange for which agent to get status of
    # RETURNS:
    #   active: <boolean> - True if agent is active
    #
    def getAgentStatus(self, exchange):
        
        # Assume false
        active = False
        
        # Make sure exchange present in agents
        if (exchange in self.agents.keys()):
        
            # Check if agent is active
            active = self.agents[exchange].active

        return active
            
    