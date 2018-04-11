'''
startServer.py by Dalofeco

This file provides the main execution for the CryptoExpert UI,
starting the CryptoExpertServer.

April 2018
'''

from WebInterface.TornadoServer import CryptoExpertServer

# Main function
if __name__ == '__main__':
    
    cryptoExpertServer = CryptoExpertServer()
    cryptoExpertServer.start()
    