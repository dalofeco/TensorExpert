'''
CryptoExpertServer.py

Defines the CryptoExpertServer class, responsible for starting
the Tornado server to serve the web application for the browser.

Encapuslated handler classes are defined for different types 
of requests.

'''


import os
import json
import time
import datetime
import tornado
from tornado.web import RequestHandler
from tornado import httpclient


from Constants import CurrencyPairs
from Analytics.CryptoAnalytics import CryptoAnalytics
from Accounts.AccountManager import AccountManager
from Authenticator.Authenticator import Authenticator
from Datasets.DatasetManager import DatasetManager
from Models.ModelManager import ModelManager
from Trainer.Trainer import DNNTrainer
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
        htmlPath = self.BASE_PATH
        
        # Define logger
        self.LOGGER = Logger("CryptoExpertServer")
        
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
                    (r'/bundle/(.*)', tornado.web.StaticFileHandler, {"path": bundlePath},),
                    (r'/js/(.*)', tornado.web.StaticFileHandler, {"path": jsPath},),
                    (r'/css/(.*)', tornado.web.StaticFileHandler, {"path": cssPath},),
                    (r'/img/(.*)', tornado.web.StaticFileHandler, {"path": imgPath},),
                    (r'/(favicon.ico)', tornado.web.StaticFileHandler, {"path": imgPath},),

                    # Serve react application
                    (r'/', CryptoExpertServer.AppHandler),
                    (r'/index.html', CryptoExpertServer.AppHandler),
                    (r'/dashboard', CryptoExpertServer.AppHandler),
                    (r'/models', CryptoExpertServer.AppHandler),
                    (r'/datasets', CryptoExpertServer.AppHandler),

                    # Credential login handler
                    (r'/login', CryptoExpertServer.LoginHandler),
                    (r'/logout', CryptoExpertServer.LoginHandler),
                    (r'/auth', CryptoExpertServer.LoginHandler),
                    (r'/register', CryptoExpertServer.LoginHandler),
                    (r'/forgot-password', CryptoExpertServer.LoginHandler),
                    
                    # Account authentication based 
                    # UI
                    # (r'/', CryptoExpertServer.AccountHandler),
                    # (r'/models', CryptoExpertServer.AccountHandler),
                    # (r'/datasets', CryptoExpertServer.AccountHandler),
                    # (r'/dashboard', CryptoExpertServer.AccountHandler),
                    # Data based requests
                    (r'/wallet', CryptoExpertServer.AccountHandler),
                    (r'/wallet/details', CryptoExpertServer.AccountHandler),
                    (r'/wallet/submitNewTransaction', CryptoExpertServer.AccountHandler),
                    (r'/wallet/csvTxUpload', CryptoExpertServer.AccountHandler),
                    (r'/transactions', CryptoExpertServer.AccountHandler),
                    (r'/ticker', CryptoExpertServer.AccountHandler),                             
                    (r'/ticker/tickers', CryptoExpertServer.AccountHandler),
                    (r'/chart', CryptoExpertServer.AccountHandler),
                    
                    # Trainer html and active handlers
                    (r'/trainer', CryptoExpertServer.HTMLHandler),
                    (r'/trainer/train', CryptoExpertServer.TrainerHandler),

                    # Chart data authenticated endpoints
                    (r'/data/prices', CryptoExpertServer.DataHandler),

                    # Datasets
                    (r'/data/datasets', CryptoExpertServer.DataHandler),

                    # Models
                    (r'/data/models', CryptoExpertServer.DataHandler),

                    # Agent status
                    (r'/agents/status', CryptoExpertServer.AgentHandler),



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
        
        # Listen on defined port
        self.http_server.listen(self.PORT)
        
        # Log server listening message
        self.LOGGER.log("Starting to listen on port: {}".format(self.PORT))
        
        # Run current tornado io loop
        tornado.ioloop.IOLoop.current().start()


    #
    # Base class for the authenticated request handlers. Provides
    #   the built-in authenticateToken function to authenticate 
    #   sessions and identify users, including other handler functions
    #
    class AuthenticatedRequestHandler(RequestHandler):
        
        #
        # Custom initialization function from tornado. RequestHandler superclass __init__
        #
        def initialize(self):
            
            # Define an authenticator and account manager as class variables
            self.authenticator = Authenticator()
            
            # Call subclass constructor
            self.constructor()
             
        #       
        # Overrideable constructor for subclass init
        #
        def constructor(self):
            pass

        #
        # Authenticate a user using the defined authenticator and
        # the token in the clients' cookies. 
        #
        # RETURNS:
        #   authenticated: <string> - username of authenticated user account
        #
        def authenticateToken(self):
            
            # Initialize authenticated to False
            authenticated = False
            
            # Get the cookies with tornado's xhtml escaping
            cookieToken = self.get_secure_cookie("auth-token")
            cookieClientID = self.get_secure_cookie("client-id")

            # Make sure cookies were set
            if cookieToken and cookieClientID:
                
                cookieToken = tornado.escape.xhtml_escape(cookieToken)
                cookieClientID = tornado.escape.xhtml_escape(cookieClientID)

                # Decode byte strings if necessary
                if type(cookieToken) == bytes:
                    cookieToken = cookieToken.decode()
                if type(cookieClientID) == bytes:
                    cookieClientID = cookieClientID.decode()

                # Authenticate user with token
                username = self.authenticator.authenticateToken(cookieToken, cookieClientID)
                    
                # Make sure username is returned to validate authentication
                if username:
                    authenticated = username

            # Clear cookies if they failed to authenticate
            if not authenticated:
                self.clear_cookie("auth-token")
                self.clear_cookie("client-id")

            return authenticated
        
        #
        # Sends the defined HTML file from html dir
        #
        #   Parameters:
        #       filename: <string> - name of HTML file to send to client
        #
        def sendHTML(self, filename):
            
            # Make sure requested file exists, and render it
            if os.path.exists(BASE_PATH + "html/" + filename):
                self.render(BASE_PATH + "html/" + filename)

        #
        # Redirects via JSON object for async js
        #
        #   Parameters:
        #       url: <string> - url to redirect to inside json 
        #
        def redirectJSON(self, url):
            
            # Write the stringified JSON object w/url
            self.write(json.dumps({"redirect_url": url}))
            return 
            
        #   
        # Write message via JSON
        #   
        #   Parameters:
        #       message: <json serializable> - message to in JSON obj 
        #
        def sendMessage(self, message):
            
            # Set header type to JSON
            self.set_header('Content-Type', 'application/json')
            
            # Write out the message
            self.write(json.dumps({"message": message}))
            return
        
        #
        # Write success msg via JSON
        #
        #   Parameters
        #       success: <boolean> - success boolean
        #
        def sendSuccess(self, success):
            
            # Set header type to JSON
            self.set_header('Content-Type', 'application/json')
            
            # Write out msg
            self.write(json.dumps({"success": success}))
            return
        
        #
        # Write err message via JSON
        #
        #   Parameters:
        #       errMessage: <string> - err msg to send in JSON
        #
        def sendError(self, errMessage):
            
            # Set header type to JSON
            self.set_header('Content-Type', 'application/json')
            
            # Write out the error msg
            self.write(json.dumps({"error": errMessage}))
            return
        
    # 
    # TrainerHandler class handles training sessions
    #
    class TrainerHandler(AuthenticatedRequestHandler):
        
        #
        # Constructor from superclass
        #
        def constructor(self):
            
            # Define logger
            self.LOGGER = Logger("TrainerHandler")
            
            # Define trainer class
            self.trainer = DNNTrainer(1.0)

        #
        # Handles an incoming Training related GET request and returns
        # the requested data in JSON format to the requestor
        #
        #   Parameters:
        #       authToken: <string> - with token value
        #       clientID: <string> - with id under which token is stored 
        #   Returns:
        #       <JSON data>
        # 
        def get(self):
            
            # LOGGING
            print(str(datetime.datetime.now()) + " - TrainerHandler GET:", self.request.uri)
            
            # Attempt to authenticate user via cookie token
            username = self.authenticateToken()
            
            # Make sure username is not None, and was successfully authenticated
            if (username):
                
                # Respond to requests for trainer page
                if self.request.uri == "/trainer":
                    
                    # Send trainer html file
                    self.sendHTML("trainer.html")
                    
                # Respond to training init request
                elif self.request.uri == "/trainer/train":
                    pass
                    
                else:
                    
                    self.LOGGER.log("404:", self.request.uri)
                    self.write("404")
                    return

    class AccountHandler(AuthenticatedRequestHandler):

        # Constructor from AuthenticatedRequestHandler
        def constructor(self):
            
            # Define an account manager
            self.accountManager = AccountManager()

            self.LOGGER = Logger("AccountManager")
            
        # Handles an incoming Account related GET request and returns
        # the requested data in JSON format to the requestor
        # PARAMETERS:
        #   authToken: <string> - with token value
        #   clientID: <string> - with id under which token is stored 
        # RETURNS to client:
        #   <JSON data>
        #
        def get(self):
            
            # Log get request
            self.LOGGER.log("AccountHandler GET: {}".format(self.request.uri))
                        
            # Attempt to authenticate user via cookie token
            username = self.authenticateToken()

            # Make sure username is not None, and was successfully authenticated
            if username:

                # Balance requests
                if self.request.uri == "/wallet/details":
                    
                    # Get the account wallet info
                    walletInfo = self.accountManager.getAccountWalletInfo(username)
                    
                    response = {
                        "profitUSD": walletInfo["profitUSD"],
                        "balances": walletInfo["balances"],
                        "value": walletInfo["value"],
                        "name": walletInfo["name"],
                        "txCount": walletInfo["txCount"]
                    }

                    # Send json dump of data
                    self.write(json.dumps(response))
                    return
                
                # Transactions request
                elif self.request.uri == "/transactions":

                    # Create wallet and get transactions data
                    accountTransactions = self.accountManager.getAccountTransactions(username)

                    # Send json dump of data
                    self.write(json.dumps(accountTransactions))
                    return
                
                # Ticker request
                elif self.request.uri == "/ticker/tickers":

                    # Define currency pairs to send
                    currencyPairs = [
                        CurrencyPairs.BTC_USD,
                        CurrencyPairs.ETH_USD,
                        CurrencyPairs.LTC_USD,
                        CurrencyPairs.ETH_BTC,
                        CurrencyPairs.LTC_BTC,
                        CurrencyPairs.ADA_BTC
                    ]
                    
                    # Get latest prices through user's wallet
                    latestPrices = self.accountManager.getAccountLatestPrices(username)

                    # Send JSON dump of latestPrices dict
                    self.write(json.dumps(latestPrices))
                    return

                # 404: Not found
                else:
                    self.LOGGER.log("404: {}".format(self.request.uri))
                    self.write("404")
                    return
                    
            # Unauthorized, redirect to login   
            else:
                self.redirect("/login")
                return

        # Define expected keys
        NEW_TX_EXPECTED_KEYS = ["currency", "baseCurrency", "pairPrice",
                     "baseUSDPrice", "side", "amount", "fee", "exchange"]
         
        #    
        # Handle authorized data submission requests
        #
        def post(self):

            # Log POST request
            self.LOGGER.log("AccountHandler POST: {}".format(self.request.uri))
            
            # Authenticate user
            username = self.authenticateToken()

            # If auth successful
            if username:
            
                # If a new tx request
                if self.request.uri == "/wallet/submitNewTransaction":

                    # Parse body
                    parsedBody = json.loads(self.request.body.decode("utf-8"))

                    # If body is properly parse
                    if parsedBody:

                        # Make sure expected values present
                        if Safe.keysInDict(parsedBody, self.NEW_TX_EXPECTED_KEYS):

                            # Create a new transaction for the user
                            self.accountManager.createNewTransaction(username, parsedBody)
                            self.sendSuccess(True)
                            return

                        else:
                            self.sendError("Insufficient data provided")
                    else:
                        self.sendError("Invalid data format supplied")

                elif self.request.uri == "/wallet/csvTxUpload":
                    print("Recieved CSV:")
                    
                    csvData = self.request.body.decode()
                    self.accountManager.addCSVTransactions(username, csvData)
                    self.sendSuccess(True)
                    return

                else:
                    print("Unrecognized request")
                    print(self.request.uri)
                    self.write("404")
            
            # Unauthenticated
            else:
                self.sendError("Unauthenticated")

    #        
    # LoginHandler class for handling login requests
    #   and issuing authentication tokens
    #
    class LoginHandler(AuthenticatedRequestHandler):
        
        # Define keys expected for registration JSON post request
        EXPECTED_REGISTRATION_KEYS = ["username", "password", "name", "lastName", "email", "walletName"]
                    
        # Constructor from AuthenticatedRequestHandler
        def constructor(self):
            
            # Define logger
            self.LOGGER = Logger("LoginHandler")
            
            # Define an account manager
            self.accountManager = AccountManager()
        
        # Handle POST requests
        def post(self):
            
            # Log request
            self.LOGGER.log("POST: {}".format(self.request.uri));
            
            print(self.request.body.decode("utf-8"));
            
            # Handle registration requests
            if self.request.uri[0:9] == "/register":
                
                # Parse the incoming data
                data = json.loads(self.request.body.decode("utf-8"))

                # Log data received
                self.LOGGER.log("Received register POST request data: {}".format(data))
                
                # Make sure all expected keys are specified in data
                if Safe.keysInDict(data, self.EXPECTED_REGISTRATION_KEYS):
                    
                    # Define account data
                    accountData = {
                        "name": data['name'],
                        "lastName": data['lastName'],
                        "username": data['username'],
                        "email": data['email'],
                    }
                    
                    # Try to create the new account
                    if self.accountManager.createNewAccount(accountData):
                
                        # Define credentials object
                        credentials = {'username': data['username'],
                                       'password': data['password']}
                
                        # Register credentials with authenticator
                        clientID = self.authenticator.registerCredentials(credentials)
                        
                        # Make sure successful
                        if clientID:
                            
                            # Redirect to login if successful
                            self.redirectJSON("/login")
                            return
                            
                        else:
                            msg = "Created account but couldn't register credentials... Uh-oh"
                            self.LOGGER.log(str(msg))
                            self.sendMessage(msg)
                            
                    else:
                        self.sendMessage("Username or email is already taken.")
                        return
                            
                # Redirect to register via JSON if registration failed
                self.sendMessage("All fields are mandatory. Make sure you have them all correctly filled.")
                return

            # Handle login requests
            elif self.request.uri[0:6] == "/login":
                
                # Parse incoming request body
                data = json.loads(self.request.body.decode("utf-8"))
                
                # Make sure expected values are present
                if Safe.keysInDict(data, ['username', 'password']):
                    
                    # Define credentials obj
                    credentials = { 'username': data['username'],
                                    'password': data['password'] }
                    
                    # Attempt to authenticate the user
                    authToken, clientID = self.authenticator.authenticateCredentials(credentials)
                    
                    # Make sure successfully authenticated
                    if clientID and authToken:
                        
                        # Set secure cookies for authentication
                        self.set_secure_cookie("client-id", clientID)
                        self.set_secure_cookie("auth-token", authToken)
                        
                        # Redirect to index page on succesful login
                        self.redirectJSON("/")
                        return
                        
                # If login failed, redirect to login with fail msg
                self.sendMessage("Login failed!")
                return

        # Handle GET requests
        def get(self):
            
            self.LOGGER.log("GET: {}".format(self.request.uri))

            # Define auth app urls
            auth_app_urls = ["/login", "/register"]
            
            # Handle login requests
            if self.request.uri in auth_app_urls:

                # Send index.html app page
                self.render(BASE_PATH + "/index.html")
                return

            # Handle log out requests
            elif self.request.uri[0:7] == "/logout":

                # Attempt authentication by token
                if self.authenticateToken():

                    client_id = self.get_secure_cookie("client-id")

                    if client_id:

                        # Deauth token for future use
                        self.authenticator.deauthToken(client_id.decode())

                else:
                    print("Not authenticated for logout...")

                # Clear user cookie
                self.clear_cookie("auth-token")
                self.clear_cookie("client-id")

            # Handle auth state checks
            elif self.request.uri[0:5] == "/auth":

                # Determine if authenticated
                if self.authenticateToken():

                    # Send auth state
                    self.write(json.dumps({'auth': True}))

                # Failed to authenticate token
                else:
                    # Send false auth result
                    self.write(json.dumps({'auth': False}))

                return

            # Redirect to index page
            self.redirectJSON("/")
            return

    #
    # Handle GET requests for unprotected HTTP requests (usually HTML files)
    # For handling files via HTTP requests
    #
    class DataHandler(AuthenticatedRequestHandler):

        #
        # Constructor from AuthenticatedRequestHandler
        #
        def constructor(self):

            # Define the crypto analytics helper for data
            # self.cryptoAnalytics = CryptoAnalyitics()

            # Define logger instance
            self.LOGGER = Logger("DataHandler")

        #
        # Handler for GET functions to server database data
        #
        def get(self):

            # LOGGING
            self.LOGGER.log("DataHandler GET: {}".format(self.request.uri))

            # Authenticate user and get username
            username = self.authenticateToken()

            # If a data request for prices
            if self.request.uri[0:12] == "/data/prices":

                # Get query arguemnt or default to GDAX
                exchange = self.get_query_argument("exchange", default="GDAX")
                currencyPair = self.get_query_argument("currencyPair", default="BTC-USD")

                # Define start/end times to last 12 hrs
                endTime = time.time()
                startTime = endTime - (60 * 60 * 12)

                # Define interval tuple
                interval = (startTime, endTime)

                # Define crypto analytics helper
                cryptoAnalytics = CryptoAnalytics(exchange)

                # Get prices from analytics helper
                prices = cryptoAnalytics.getIntervalPrices(currencyPair, interval)
                media = cryptoAnalytics.getIntervalMediaEntries(interval)

                # Log prices sent
                self.LOGGER.log("Sent {0} prices and {1} media for interval [{2}] in {3:.2f} seconds.".format(len(prices), len(media), interval, time.time() - endTime))

                # Define data schema to send as json
                data = {
                    'prices': prices,
                    'media': media
                }

                # Write out to client
                self.write(json.dumps(data))
                return

            # Data request for datasets listing
            elif self.request.uri[0:14] == "/data/datasets":

                # Create a dataset manager
                datasetManager = DatasetManager()

                # Send dataset summaries from dataset manager
                self.write(json.dumps(datasetManager.getDatasetSummaries()))

            elif self.request.uri[0:12] == "/data/models":

                # Create a model manager
                modelManager = ModelManager()

                # Send model sumarries from model manager
                self.write(json.dumps(modelManager.getModelSummaries()))

            else:
                # Write 404 not found
                self.write("404")
                return

    #
    # Handle GET requests for unprotected HTTP requests (usually HTML files)
    # For handling files via HTTP requests
    #
    class AgentHandler(AuthenticatedRequestHandler):

        #
        # Constructor from AuthenticatedRequestHandler
        #
        def constructor(self):

            # Define logger instance
            self.LOGGER = Logger("AgentHandler")

            # Define URL for agent status queries
            self.STATUS_URL = "http://127.0.0.1:8726/status"

        #
        # Handler for GET functions to server database data
        #
        async def get(self):

            # LOGGING
            self.LOGGER.log("DataHandler GET: {}".format(self.request.uri))

            # Authenticate user and get username
            username = self.authenticateToken()

            # If a data request for prices
            if self.request.uri[0:14] == "/agents/status":

                httpClient = httpclient.AsyncHTTPClient()

                try:

                    # Fetch the status through async request to agent server
                    response = await httpClient.fetch(self.STATUS_URL)

                    print(response)

                    # Verify proper response code and nonnull body
                    if response.code == 200 and response.body:

                        # Forward the status in body
                        self.write(response.body)
                    else:
                        self.send_error(503)

                except httpclient.HTTPError as e:
                    self.send_error(503)
                    self.LOGGER.log("HTTP Client Error: " + str(e))

                except ConnectionRefusedError as e:
                    self.send_error(503)
                    self.LOGGER.log("Connection Refused: Agents offline.")

                except Exception as e:
                    self.send_error(500)
                    print("Error: " + str(e))

                finally:
                    httpClient.close()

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

    #
    # RequestHandler class that handles requests for frontend app
    #
    class AppHandler(RequestHandler):

        #
        # Custom RequestHandler initialization hook for subclasses from superclass
        #
        def initialize(self):

            # Define base path for html files
            self.BASE_PATH = BASE_PATH
            self.LOGGER = Logger("AppHandler")

        #
        # Define get function for handling requests
        #
        #   Parameters
        #       query: <string> - query string
        #
        def get(self):

            # Logging
            self.LOGGER.log("GET: {}".format(self.request.uri))

            # Define valid app urls
            valid_app_urls = ["/", "/index.html", "/dashboard", "/models", "/datasets"]

            # Send app html if url in defined valid app urls
            if self.request.uri in valid_app_urls:

                # Send index.html file
                self.render(self.BASE_PATH + "index.html")

            # Else, GET is not recognized
            else:
                self.LOGGER.log("Invalid app request: {}".format(self.request.uri))
                self.write("404")

