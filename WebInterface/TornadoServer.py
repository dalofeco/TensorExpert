import tornado
from tornado.web import RequestHandler
import os, sys
import base64, json

from Traders.Wallet import Wallet

BASE_PATH = os.getcwd() + "/WebInterface/"

class CryptoExpertServer():
    
    # Constructor
    def __init__(self, port=8080):
        
        self.PORT = port
        self.BASE_PATH = BASE_PATH
        
        jsPath = self.BASE_PATH + "js/"
        cssPath = self.BASE_PATH + "css/"
        vendorPath = self.BASE_PATH + "vendor/"
        
        # Define tornado web application urls
        application = tornado.web.Application([
            (r'/js/(.*)', tornado.web.StaticFileHandler, {"path": jsPath},),
            (r'/css/(.*)', tornado.web.StaticFileHandler, {"path": cssPath},),
            (r'/vendor/(.*)', tornado.web.StaticFileHandler, {"path": vendorPath},),
            (r'/balances', CryptoExpertServer.WalletHandler),
            (r'/transactions', CryptoExpertServer.WalletHandler),
            (r'/newTransaction', CryptoExpertServer.WalletHandler),
            (r'/(.*)', CryptoExpertServer.HTMLHandler),
        ])
        
        self.http_server = tornado.httpserver.HTTPServer(application)
        

    # Starts server listening
    def start(self):
        
        # Listen on defined port
        self.http_server.listen(self.PORT)
        
        print("Starting to listen on port:", self.PORT)
        
        # Run current tornado io loop
        tornado.ioloop.IOLoop.current().start()
        
    # Handle requests for wallet info
    class WalletHandler(RequestHandler):
        
        # GET handler for Wallet requests
        def get(self):
            
            # Logging
            print("WALLET GET:", self.request.uri)
            
            # Balance requests
            if (self.request.uri == "/balances"):
                
                # Create wallet and get data
                wallet = Wallet("CryptoWal", os.getcwd() + "/Traders/TradeBook.csv")
                data = wallet.getWalletData()
                
                # Send json dump of data
                self.write(json.dumps(data))
                
            # Transactions request
            elif (self.request.uri == "/transactions"):
                
                # Create wallet and get transactions data
                wallet = Wallet("CryptoWal", os.getcwd() + "/Traders/TradeBook.csv")
                data = wallet.exportTransactions()
                
                # Send json dump of data
                self.write(json.dumps(data))
                
            # 404: Not found
            else:
                self.write("404")
                
        def post(self, data):
            
            print("POST")
            print(data)
        
    # Handle GET requests for HTML files
    class HTMLHandler(RequestHandler):
        
        # Define get function for handling requests
        def get(self, query):
            
            # Define base path for html files 
            basePath = BASE_PATH + "html/"
            
            print("HTML GET:", query)
            

            if os.path.exists(basePath + query): 
                self.render(basePath + query)
            elif query == "favicon.ico":
                with open(BASE_PATH + 'resources/favicon.ico', 'rb') as iconFile:
                    self.write(iconFile.read())
            else:
                print("Unrecognized GET:", self.request.uri)
                self.write("404")
                
      