'''
CryptoExpert.py by Dalofeco

This file provides the main execution for the CryptoExpert system,
starting the AgentManager. UI is started separately for now.

'''

from Agents.AgentManager import AgentManager
from Constants.Exchanges import Exchanges
from Constants.MediaSources import MediaSources
import keyboard
import asyncio
import sys
import time

if __name__ == '__main__':

    # Create an agent manager using supported exchanges and media sources
    agentManager = AgentManager(["GDAX", "BINANCE"], list(MediaSources['RSS'].keys()))

    def qListener(event):
        print("Sending STOP Signal Sent to Agents")
        agentManager.stop()

        # Sleep five seconds to allow for graceful stopping
        time.sleep(5)

        # !!!! FIND NEW WAY TO EXIT (SYS.EXIT does not work!!!)
        sys.exit()

    # Set listener on q key for stopping agents
    keyboard.on_press_key('q', qListener)

    # Start the agent
    agentManager.start()
    
    

