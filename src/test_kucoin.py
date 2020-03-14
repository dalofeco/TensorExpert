from Agents.CryptoAgent import KucoinAgent
import asyncio

agent = KucoinAgent("KUCOIN", ["XYO-BTC"])
agent.active = True
asyncio.get_event_loop().run_until_complete(agent.run())
