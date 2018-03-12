from Agents.BinanceAgent import BinanceAgent
from Databases import CurrencyPairs
import asyncio

if __name__ == '__main__':
    
    exchange = "BINANCE"
    currencyPairs = [CurrencyPairs.LTC_BTC, CurrencyPairs.ETH_BTC]
    
    
    # Create binance agent
    binanceAgent = BinanceAgent(exchange, currencyPairs)

    asyncio.ensure_future(binanceAgent.start())
    
    # Gets event loop and runs infinitely 
    loop = asyncio.get_event_loop()
    loop.run_forever()
