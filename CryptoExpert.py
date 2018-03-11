from Agents.AgentManager import AgentManager

EXCHANGES = ["GDAX", "BINANCE"]


# Main function
if __name__ == '__main__':
    
    # Define agent manager and start him
    agentManager = AgentManager(EXCHANGES)
    agentManager.start()

