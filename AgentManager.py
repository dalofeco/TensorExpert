from Agents.GDAXAgent import GDAXAgent
import threading, time
import asyncio

if __name__ == '__main__':
    
    CURRENCY_PAIRS = ["BTC-USD", 'ETH-USD', 'LTC-USD', 'ETH-BTC', 'LTC-BTC']
    EXCHANGE = "GDAX"
    
    # Define agent
    agent = GDAXAgent(EXCHANGE, CURRENCY_PAIRS);
    
    # Get asyncio event loop
    loop = asyncio.get_event_loop()
        
    # Run agent connection
    loop.run_until_complete(agent.start())
    loop.close()
    