'''
startServer.py by Dalofeco

This file provides the main execution for the CryptoExpert UI,
starting the CryptoExpertServer.

April 2018
'''

from WebInterface.CryptoExpertServer.CryptoExpertServer import CryptoExpertServer

# Main function
if __name__ == '__main__':
    
    cryptoExpertServer = CryptoExpertServer()
    cryptoExpertServer.start()
    