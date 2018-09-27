'''
CryptoExpert.py by Dalofeco

This file provides the main execution for the CryptoExpert system,
starting the AgentManager. UI is started separately for now.

'''

from Agents.AgentManager import AgentManager

if __name__ == '__main__':
    
    # Define exchanges for agent manager
    EXCHANGES = ["GDAX", "BINANCE"]
        
    # Define media sources
    MEDIA_SOURCES = ["COINDESK", "CCN", "COINTELEGRAPH", "BTCWIRES"]
    
    # Create an agent manager and start
    agentManager = AgentManager(EXCHANGES, MEDIA_SOURCES)
    agentManager.start()
    
    

