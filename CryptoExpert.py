'''
CryptoExpert.py by Dalofeco

This file provides the main execution for the CryptoExpert system,
starting the AgentManager. UI is started separately for now.

April 2018
'''

from Agents.AgentManager import AgentManager

if __name__ == '__main__':
    
    # Define exchanges for agent manager
    EXCHANGES = ["GDAX", "BINANCE"]
    
    agentManager = AgentManager(EXCHANGES)
    agentManager.start()
    
    

