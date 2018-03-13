import tornado
from tornado.web import RequestHandler
import os, sys
import base64, json

from Traders.Wallet import Wallet
from Databases.Exchanges import Exchanges
from Databases import CurrencyPairs
from Databases.MongoHelper import MongoHelper

BASE_PATH = os.getcwd() + "/WebInterface/"

class CryptoExpertServer():
    
    # Constructor
    def __init__(self, port=443):
        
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
            (r'/tickers', CryptoExpertServer.WalletHandler),
            (r'/(.*)', CryptoExpertServer.HTMLHandler),
        ])
        
        self.http_server = tornado.httpserver.HTTPServer(application, ssl_options={
            "certfile": self.BASE_PATH + "/crt/ce.crt",
            "keyfile": self.BASE_PATH + "/crt/ce.key"
        })
        

    # Starts server listening
    def start(self):
        
        # Listen on defined port
        self.http_server.listen(self.PORT)
        
        print("Starting to listen on port", self.PORT)
        
        # Run current tornado io loop
        tornado.ioloop.IOLoop.current().start()
        
    # Handle requests for wallet info
    class WalletHandler(RequestHandler):
        
        # GET handler for Wallet requests
        def get(self):
            
            print("WalletHandler GET:", self.request.uri)
            
            # Balance requests
            if (self.request.uri[0:9] == "/balances"):
                
                # Create wallet and get data
                wallet = Wallet("CryptoWal", os.getcwd() + "/Traders/TradeBook.csv")
                data = wallet.getWalletData()
                
                # Send json dump of data
                self.write(json.dumps(data))
                
            # Transactions request
            elif (self.request.uri[0:13] == "/transactions"):
                
                # Create wallet and get transactions data
                wallet = Wallet("CryptoWal", os.getcwd() + "/Traders/TradeBook.csv")
                data = wallet.exportTransactions()
                
                # Send json dump of data
                self.write(json.dumps(data))
                
            elif (self.request.uri == "/tickers"):
                currencyPairs = [
                    CurrencyPairs.BTC_USD,
                    CurrencyPairs.ETH_USD,
                    CurrencyPairs.LTC_USD,
                    CurrencyPairs.ETH_BTC,
                    CurrencyPairs.LTC_BTC,
                    CurrencyPairs.ADA_BTC
                ]
                
                # Sends latest prices from database
                self.sendLatestPriceFromDB(currencyPairs)
                
            # 404: Not found
            else:
                self.write("404")
                
        def post(self, data):
            
            print("POST")
            print(data)
            
        # Sends latest price for specified currency from database
        def sendLatestPriceFromDB(self, currencyPairs):
            # define currency pairs#
            
            wallet = Wallet("CryptoWal", os.getcwd() + "/Traders/TradeBook.csv")
            data = wallet.getLatestPrice(currencyPairs)

            self.write(json.dumps(data))
            return
            
        # Uses JSON stores instead of database
        def sendLatestPriceFromJSON(self, currencyPairs):
            
            latestPrices = {}
            exchangesPairs = {
                "GDAX": [
                    CurrencyPairs.BTC_USD,
                    CurrencyPairs.ETH_USD,
                    CurrencyPairs.LTC_USD,
                    CurrencyPairs.ETH_BTC,
                    CurrencyPairs.LTC_BTC
                ],
                "BINANCE": [
                    CurrencyPairs.ADA_BTC
                ]
            }

            # For each exchange
            for name in exchangesPairs.keys():

                latestPrices[name] = {}

                # For each currency pair
                for currencyPair in exchangesPairs[name]:

                    # Define a mongo helper and fetch the last price
                    with open(BASE_PATH + "tickers/" + name + "-" + currencyPair + ".json", "r") as readFile:
                        latestPrices[name][currencyPair] = json.loads(readFile.read())

            # Send JSON dump of latestPrices dict
            self.write(json.dumps(latestPrices))
        
    # Handle GET requests for HTML files
    class HTMLHandler(RequestHandler):
        
        # Define get function for handling requests
        def get(self, query):
            
            # Define base path for html files 
            basePath = BASE_PATH + "html/"
            
            print("HTMLHandler GET:", query)
            

            if os.path.exists(basePath + query): 
                self.render(basePath + query)
            elif query == "favicon.ico":
                with open(BASE_PATH + 'resources/favicon.ico', 'rb') as iconFile:
                    self.write(iconFile.read())
            else:
                print("Unrecognized GET:", self.request.uri)
                self.write("404")
                
      