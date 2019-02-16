'''
startServer.py by Dalofeco

This file provides the main execution for the CryptoExpert UI,
starting the CryptoExpertServer.

April 2018
'''

from WebInterface.CryptoExpertServer.CryptoExpertServer import CryptoExpertServer
import faulthandler

# Main function
if __name__ == '__main__':

    with open("Logs/TS-dump.log", "w+") as dumpFile:
        faulthandler.enable(file=dumpFile)
    
        cryptoExpertServer = CryptoExpertServer()
        cryptoExpertServer.start()

        faulthandler.disable()
        dumpFile.close()

