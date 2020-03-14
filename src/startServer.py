'''
startServer.py by Dalofeco

This file provides the main execution for the TensorExpert UI,
starting the TensorExpertServer.

April 2018
'''

from WebInterface.TensorExpertServer.TensorExpertServer import TensorExpertServer
import faulthandler

# Main function
if __name__ == '__main__':

    with open("Logs/TS-dump.log", "w+") as dumpFile:
        faulthandler.enable(file=dumpFile)
    
        cryptoExpertServer = TensorExpertServer()
        cryptoExpertServer.start()

        faulthandler.disable()
        dumpFile.close()

