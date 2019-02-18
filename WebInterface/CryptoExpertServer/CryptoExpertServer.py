'''
CryptoExpertServer.py

Defines the CryptoExpertServer class, responsible for starting
the Tornado server to serve the web application for the browser,
and the backend data interface.

Handler classes are defined for different request scopes.

'''


import os
import json
import tornado
import asyncio
from tornado.web import RequestHandler

from WebInterface.CryptoExpertServer.AccountHandler import AccountHandler
from WebInterface.CryptoExpertServer.AppHandler import AppHandler
from WebInterface.CryptoExpertServer.AgentHandler import AgentHandler
from WebInterface.CryptoExpertServer.DatasetHandler import DatasetHandler
from WebInterface.CryptoExpertServer.LoginHandler import LoginHandler
from WebInterface.CryptoExpertServer.ModelHandler import ModelHandler
from WebInterface.CryptoExpertServer.TrainerHandler import TrainerHandler
from WebInterface.CryptoExpertServer.TrainerHandler import TrainerWebSocketHandler

from Accounts.AccountManager import AccountManager
from Datasets.DatasetManager import DatasetManager
from Models.ModelManager import ModelManager
from Trainer.TrainerManager import TrainerManager

from utils.Logger import Logger
from utils import Safe


BASE_PATH = os.getcwd() + "/WebInterface/"


# ----------------------------------------------------------- #
#                     CryptoExpertServer                      #
#   Defines a class to handle a tornado web application that  #
#   establishes the link between request and handler classes  #
# ----------------------------------------------------------- #
class CryptoExpertServer:
    
    # Constructor
    def __init__(self, port=443):
        
        # Class variables definitions
        self.PORT = port

        # Define server base path
        self.BASE_PATH = BASE_PATH

        # Define the paths for static files
        bundlePath = self.BASE_PATH + "bundle/"
        jsPath = self.BASE_PATH + "js/"
        cssPath = self.BASE_PATH + "css/"
        imgPath = self.BASE_PATH + "img/"

        # Define logger
        self.LOGGER = Logger("CryptoExpertServer")
        
        # Define account, dataset, and model managers
        self.accountManager = AccountManager()
        self.datasetManager = DatasetManager()
        self.modelManager = ModelManager()
        self.trainerManager = TrainerManager()
        
        try:
            # Open the cookie secret file
            with open(self.BASE_PATH + "secure/cookie-secret.json") as secretFile:

                # Load the cookie secret onto a variable
                secret = json.loads(secretFile.read())['cookie-secret']

                # Define options for the web application
                options = {
                    "cookie_secret": secret,
                    "login_url": "/login",
                    "debug": True,
                }

                # Define tornado web application urls
                application = tornado.web.Application([

                    # Static files 
                    (r'/bundle/(.*)',   tornado.web.StaticFileHandler, {"path": bundlePath},),
                    (r'/js/(.*)',       tornado.web.StaticFileHandler, {"path": jsPath},),
                    (r'/css/(.*)',      tornado.web.StaticFileHandler, {"path": cssPath},),
                    (r'/img/(.*)',      tornado.web.StaticFileHandler, {"path": imgPath},),
                    (r'/(favicon.ico)', tornado.web.StaticFileHandler, {"path": imgPath},),

                    # Serve react application
                    (r'/',              AppHandler),
                    (r'/dashboard',     AppHandler),
                    (r'/models',        AppHandler),
                    (r'/datasets',      AppHandler),
                    (r'/trainers',      AppHandler),

                    # Credential login handler
                    (r'/login',             LoginHandler, dict(AccountManager=self.accountManager)),
                    (r'/logout',            LoginHandler, dict(AccountManager=self.accountManager)),
                    (r'/auth',              LoginHandler, dict(AccountManager=self.accountManager)),
                    (r'/register',          LoginHandler, dict(AccountManager=self.accountManager)),
                    (r'/forgot-password',   LoginHandler, dict(AccountManager=self.accountManager)),
                    
                    # Account authentication based 
                    # (r'/models', CryptoExpertServer.AccountHandler),
                    # (r'/datasets', CryptoExpertServer.AccountHandler),
                    # (r'/dashboard', CryptoExpertServer.AccountHandler),

                    # Account based requests
                    (r'/wallet',                        AccountHandler, dict(AccountManager=self.accountManager)),
                    (r'/wallet/details',                AccountHandler, dict(AccountManager=self.accountManager)),
                    (r'/wallet/submitNewTransaction',   AccountHandler, dict(AccountManager=self.accountManager)),
                    (r'/wallet/csvTxUpload',            AccountHandler, dict(AccountManager=self.accountManager)),
                    (r'/transactions',                  AccountHandler, dict(AccountManager=self.accountManager)),
                    (r'/ticker',                        AccountHandler, dict(AccountManager=self.accountManager)),
                    (r'/ticker/tickers',                AccountHandler, dict(AccountManager=self.accountManager)),
                    (r'/chart',                         AccountHandler, dict(AccountManager=self.accountManager)),
                    
                    # Trainer html and active handlers
                    # (r'/trainer/startTrainer', TrainerHandler),

                    # Dataset  request endpoints
                    (r'/data/prices',                   DatasetHandler, dict(DatasetManager=self.datasetManager)),
                    (r'/data/datasets',                 DatasetHandler, dict(DatasetManager=self.datasetManager)),
                    (r'/data/datasets/create',          DatasetHandler, dict(DatasetManager=self.datasetManager)),
                    (r'/data/datasets/delete',          DatasetHandler, dict(DatasetManager=self.datasetManager)),
                    (r'/data/datasets/data/([^/]*)',    DatasetHandler, dict(DatasetManager=self.datasetManager)),

                    # Model Handler
                    (r'/data/models',                   ModelHandler, dict(ModelManager=self.modelManager)),
                    (r'/data/models/create',            ModelHandler, dict(ModelManager=self.modelManager)),
                    (r'/data/models/delete',            ModelHandler, dict(ModelManager=self.modelManager)),
                    (r'/data/models/update',            ModelHandler, dict(ModelManager=self.modelManager)),

                    # Trainer Handler
                    (r'/data/trainers',                 TrainerHandler, dict(TrainerManager=self.trainerManager)),
                    (r'/data/trainers/create',          TrainerHandler, dict(TrainerManager=self.trainerManager)),
                    (r'/data/trainers/delete',          TrainerHandler, dict(TrainerManager=self.trainerManager)),
                    (r'/data/trainers/startTrainer',           TrainerHandler, dict(TrainerManager=self.trainerManager)),
                    (r'/trainers/startTrainer/status',         TrainerWebSocketHandler, dict(TrainerManager=self.trainerManager)),

                    # Agent endpoint
                    (r'/agents/status', AgentHandler),

                    # And a handler for all else (*WARNING: ONLY FOR NOW*)
                    # (r'/(.*)', CryptoExpertServer.HTMLHandler),
                ], **options)

                # Define the class HTTP server with defined certificates for SSL
                self.http_server = tornado.httpserver.HTTPServer(application, ssl_options={
                    "certfile": self.BASE_PATH + "/secure/ce.crt",
                    "keyfile": self.BASE_PATH + "/secure/ce.key"
                })

        except FileNotFoundError:
            print("Certificate data is missing. Check the documentation for more details.")
            return

    # Starts server listening
    def start(self):

        try:
        
            # Listen on defined port
            self.http_server.listen(self.PORT)

            # Log server listening message
            self.LOGGER.log("Starting to listen on port: {}".format(self.PORT))

            # Run asyncio io loop
            asyncio.get_event_loop().run_forever().start()

        except KeyboardInterrupt:

            # Gather and cancel all tasks
            asyncio.gather(*asyncio.Task.all_tasks()).cancel()

            # Stop and close the loop
            asyncio.get_event_loop().stop()
            asyncio.get_event_loop().close()
        
    #
    # RequestHandler class that handles HTML file requests
    #
    class HTMLHandler(RequestHandler):

        #
        # Custom RequestHandler initialization hook for subclasses from superclass
        #
        def initialize(self):

            # Define base path for html files
            self.BASE_PATH = BASE_PATH
            self.HTML_BASE_PATH = BASE_PATH + "html/"

            self.LOGGER = Logger("HTMLHandler")

        #
        # Define get function for handling requests
        #
        #   Parameters
        #       query: <string> - query string
        #
        def get(self, query):

            # Logging
            self.LOGGER.log("HTMLHandler GET: {}".format(query))

            # Make sure requested file exists, and render it
            if os.path.exists(self.HTML_BASE_PATH + query):
                self.render(self.HTML_BASE_PATH + query)

            # If query is for favicon, send it
            elif query == "favicon.ico":
                with open(self.BASE_PATH + 'resources/favicon.ico', 'rb') as iconFile:
                    self.write(iconFile.read())

            # Else, GET is not recognized
            else:
                self.LOGGER.log("Unrecognized GET: {}".format(self.request.uri))
                self.write("404")



