'''
CryptoExpert.py by Dalofeco

This file provides the main execution for the CryptoExpert system

March 2018
'''

from Agents.AgentManager import AgentManager

EXCHANGES = ["GDAX", "BINANCE"]

# Main function
if __name__ == '__main__':
    
    # Define agent manager and start him
    agentManager = AgentManager(EXCHANGES)
    agentManager.start()

