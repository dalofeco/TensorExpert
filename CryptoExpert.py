'''
CryptoExpert.py by Dalofeco

This file provides the main execution for the CryptoExpert system,
starting the AgentManager. UI is started separately for now.

'''

from Agents.AgentManager import AgentManager
from Constants.Exchanges import Exchanges
from Constants.MediaSources import MediaSources

if __name__ == '__main__':

    # Create an agent manager using supported exchanges and media sources
    agentManager = AgentManager(["GDAX", "BINANCE"], list(MediaSources['RSS'].keys()))

    # Start the agent
    agentManager.start()
    
    

