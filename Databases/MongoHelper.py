'''
MongoHelper.py by Dalofeco

The MongoHelper class provides helper classes for accessing data stored
within the MongoDB instance. Contains Auth and CryptoTicker helpers, for
managing authentication and price ticker data respectively.

March 2018
'''

import time, sys
from pymongo import MongoClient
from Databases.Exchanges import Exchanges  
from utils import Safe

# Define the URL for the MongoDB server
_MONGO_HOST = '192.168.0.102';
_MONGO_PORT = 27017

# BASE CLASS for MongoHelpers

class MongoHelper():
    
    # Constructor builds an instance of the MongoHelper
    # and connects it to the database specified
    # 
    def __init__(self, db_name, collection_name):
        
        self._client = MongoClient(_MONGO_HOST, _MONGO_PORT)
        self._db = self._client[db_name]
        self._collection = self._db[collection_name]
        
        self.constructor()
        
    # Overrideable constructor for subclass customization
    def constructor(self):
        pass

# Database helper for AccountManager class
class AccountsMongoHelper():
    
    # Details every account should have
    EXPECTED_ACCOUNT_DETAILS = ["username", "name", "lastName", "email", "walletName"]
    
    # Define DB related class constants
    _ACCOUNTS_DB_NAME = "Accounts"
    _ACCOUNT_DATA_COLLECTION_NAME ="AccountData" 

    # Constructor builds an instance of AccountsMongoHelper
    # and connects it to the database
    def __init__(self):
        
        # Initialize MongoClient
        self._client = MongoClient(_MONGO_HOST, _MONGO_PORT)
        
        # Get the database and collections from mongo
        self._db = self._client[self._ACCOUNTS_DB_NAME];
        self._collection = self._db[self._ACCOUNT_DATA_COLLECTION_NAME]
        
        # Create username index for performant queries
        # self._collection.createIndex({"username": 1})
        
        
    # Adds a new account to the accounts collection in the
    # MongoDB database. 
    #
    # PARAMETERS:
    #   account: <Account> - account object to add
    # RETURNS:
    #   success: <boolean> - success value of adding account
    #    
    def addAccount(self, accountDetails):
        
        # Initialize success to false
        success = False
        
        # Make sure all expected keys are present
        if (Safe.keysInDict(accountDetails, self.EXPECTED_ACCOUNT_DETAILS)):

            # If there already exists an entry with the same username
            if (self._collection.find_one({'username': accountDetails['username']})):

                print("addAccount(): Account already exists")

            # Else, make sure all details are present
            elif (Safe.keysInDict(accountDetails, self.EXPECTED_ACCOUNT_DETAILS)):

                # Add to accounts collection in db and mark success
                self._collection.insert_one(accountDetails)
                success = True

            # DEBUGGING LOGGING
            else:
                print("Insufficient details in addAccount() from account.export()")

        return success

    
    # Updates an existing account with the new provided details
    # in the parameter account object.
    #
    # PARAMETERS:
    #   account: <Account> - account object to add
    # RETURNS:
    #   success: <boolean> - success value of adding account
    #    
    def updateAccount(self, accountDetails):
        
        # Initialize success to false
        success = False
        
        # Make sure all expected keys are present
        if (Safe.keysInDict(accountDetails, self.EXPECTED_ACCOUNT_DETAILS)):

            # Define the username find query
            query = {'username': accountDetails['username']}

            # If there already exists an entry with the same username
            if not (self._collection.find(query).limit(1)):

                print("updateAccount(): Account does not exist")

            # Else, make sure all details are present
            elif (Safe.keysInDict(accountDetails, self.EXPECTED_ACCOUNT_DETAILS)):

                # Replace account details in collection and mark success
                self._collection.find_one_and_replace(query, accountDetails)
                success = True

            # DEBUGGING LOGGING
            else:
                print("Insufficient details in updateAccount() from account.export()")

        return success
        
        
    # Gets and returns the account for the specified username
    # from the accounts collection. Returns None if not found.
    #
    # PARAMETERS:
    #   username: <string> - username with which the user registered
    # RETURNS:
    #   account: {} - account object fetched
    #       NONE if not found
    #
    def getAccountForUsername(self, username):
    
        # Initialize account to None
        account = None
        
        # Find entry for username
        accountEntry = self._collection.find_one({'username': username})
        
        # Make sure the account entry was found
        if (accountEntry):
            
            # Set the account return value to the entry
            account = accountEntry
        
        return account
    
    # Gets and returns all accounts present in the database
    # from the accounts collection. Returns empty dict if empty.
    #
    # PARAMETERS:
    #   username: username with which the user registered
    # RETURNS:
    #   accounts: { username: {Account} }
    #       empty {} if none found
    #
    def getAllAccounts(self):
        
        accounts = {}
        
        accountEntries = self._collection.find()
        
        # Iterate through all entries
        for accountEntry in accountEntries:
            
            # Make sure all expected values are present
            if (Safe.keysInDict(accountEntry, self.EXPECTED_ACCOUNT_DETAILS)):
            
                # Save to accounts dict by username
                accounts[accountEntry['username']] = accountEntry
    
            else:
                print("Insufficient details in account DB entry")

                
                
# Database helper for Authenticator class 
class AuthMongoHelper(MongoHelper):

    # Define DB related class constants 
    _ACCOUNTS_DB_NAME = "Accounts"
    _AUTH_COLLECTION_NAME = "Authentication"
    _EXPECTED_CREDENTIAL_KEYS = ["username", "clientID", "credentials", "salt", "token"]
    
    
    def __init__(self):
        
        # Initialize MongoClient
        self._client = MongoClient(_MONGO_HOST, _MONGO_PORT)

        # Get the database and collections from mongo
        self._db = self._client[self._ACCOUNTS_DB_NAME];
        self._collection = self._db[self._AUTH_COLLECTION_NAME]
        
        # Create index for client ID for performant queries
        #self._collection.createIndex("clientID", 1)
        
    
    # Adds the credentials entry in the database for
    # a new specified clientID. Makes sure no overwriting
    # takes place
    #
    # PARAMETERS:
    #   credentials: { <ALL VALUES IN self._EXPECTED_CREDENTIAL_KEYS }
    # RETURNS:
    #   success: boolean value denoting success of function
    #
    def registerCredentials(self, credentials):
        
        # Define success boolean
        success = False

        # Make sure credentials content is present
        if (Safe.keysInDict(credentials, self._EXPECTED_CREDENTIAL_KEYS)):
            
            # Define find query
            query = {'username': credentials['username']}
            
            # Try to find an entry in the database
            credentialsCursor = self._collection.find_one(query)

            # Make sure no entry was found
            if not (credentialsCursor):

                # Store the credentials
                self._collection.insert_one(credentials)
                
                # Mark success
                success = True

            # Entry already exists for clientID
            else:
                print("registerCredentials(): username already exists in auth database") 

        # Credentials data doesn't have necessary entries
        else:
            print("registerCredentials(): credentials does not contain the right data")
        
        return success
    
    
    # Removes the credentials entry in the database for
    # the specified clientID. (WARNING: DELETE OPERATION)
    #
    # PARAMETERS:
    #   clientID: <string>
    # RETURNS:
    #   success: <boolean> - value denoting success of function
    #
    def unregisterCredentials(self, clientID):
        
        # Initialize success to false
        success = False
        
        # Attempt deletion and get results
        result = self._collection.delete_one({'clientID': clientID})
        
        # Make sure one was deleted as expected
        if (result.deleted_count == 1):
            success = True
            
        return success
    
    
    # Updates the credentials entry in the database for
    # an existing clientID. This will only overwrite old
    # entries, replacing their contents new credentials. 
    #
    # PARAMETERS:
    #   credentials: { keys in self._EXPECTED_CREDENTIAL_KEYS }
    # RETURNS:
    #   success: <boolean>
    #
    def updateCredentials(self, credentials):
        
        # Define success boolean
        success = False
            
        # Make sure credentials content is present
        if (Safe.keysInDict(credentials, self._EXPECTED_CREDENTIAL_KEYS)):
                
            # Get clientID
            clientID = credentials['clientID']
                
            # Find the existing entry for the client id
            credentialsEntry = self._collection.find({'clientID': clientID}).limit(1)
                
            # Make sure the entry was found
            if (credentialsEntry):
                    
                # Replace it with the new credentials information
                self._collection.find_one_and_replace({'clientID': clientID}, credentials)
                success = True
            
            # ClientID does not have a credentials entry that exists in the db
            else: print("updateCredentials(): clientID is not registered to the database")
            
        # Credentials data doesn't have necessary entries
        else: print("updateCredentials(): credentials does not contain the right data")
                        
        return success
        
    
    
    # Registers an auth token for a specific client to
    # the tokens collection in the MongoDB database
    #
    # PARAMETERS:
    #   authToken: <string/byte string> 
    #   clientID: <string> unique ID identifying the client
    #
    def registerAuthToken(self, authToken, clientID):
        
        # Initialize success to false
        success = False
            
        # Get the credential entry
        credentialEntry = self._collection.find_one({'clientID': clientID})

        # Verify that an entry was found
        if (credentialEntry):
            
            # Set the new token value
            credentialEntry['token'] = authToken
        
            # Find it and replace it
            self._collection.find_one_and_replace({'clientID': clientID}, credentialEntry)
            
        else:
            print("registerAuthToken(): No entry found for supplied clientID to register token")
                  
    # Unregisters an auth token for a specific client from
    # the tokens collection in the MongoDB database
    #
    # PARAMETERS:
    #   clientID: <string> unique ID identifying the client
    #
    def unregisterAuthToken(self, clientID):
        
        # Initialize success to false
        success = False
            
        # Get the credential entry
        credentialEntry = self._collection.find_one({'clientID': clientID})

        # Verify that an entry was found
        if (credentialEntry):
            
            # Set the new token value
            credentialEntry['token'] = ""
        
            # Find it and replace it
            self._collection.find_one_and_replace({'clientID': clientID}, credentialEntry)
            
        else:
            print("unregisterAuthToken(): No entry found for supplied clientID to unregister token")
                  

     
    # Gets data entry in database for the
    # specified clientID, which should be an object.
    # Returns the entry if found, None if not found
    #
    # PARAMETERS:
    #   clientID: string
    # RETURNS:
    #   accountEntry: { }
    #       NONE if not found
    #
    def getDataForClientID(self, clientID):
        
        # Initialize credentialsEntry to None
        accountEntry = None
        
        # Make sure clientID is a string
        if (isinstance(clientID, str)):
            
            # Find the account entry for the specified clientID
            accountEntry = self._collection.find_one({'clientID': clientID})
            
        # If client id is not a string, raise exception
        else:
            raise TypeError("Cause: clientID should be a string")
            
        return accountEntry
    
    
    # Gets credentials entry in database for the
    # specified username, which should be a string.
    # Returns the entry if found, None if not found
    #
    # PARAMETERS:
    #   username: string
    # RETURNS:
    #   accountEntry: { }
    #       NONE if not found
    #
    def getDataForUsername(self, username):
        
        # Initialize credentialsEntry to None
        accountEntry = None
        
        # Make sure clientID is a string
        if (isinstance(username, str)):
            
            # Find the account entry for the specified clientID
            accountEntry = self._collection.find_one({'username': username })
            
        # If client id is not a string, raise exception
        else:
            raise TypeError("Cause: username should be a string")
            
        return accountEntry
    
    
    # Gets and returns the auth token for the specified username
    # from the token collection. Returns None if not found.
    #
    # PARAMETERS:
    #   username: username with which the user registered
    # RETURNS:
    #   authToken: { 'clientID': <string>, 'value': <string/byte string> }
    #       NONE if not found
    #
    def getAuthTokenForUsername(self, username):
    
        # Initialize authToken to None
        authToken = None
        
        # Find entry for client ID
        entry = self.getDataForUsername(username)
    
        # Make sure at least one entry was found
        if (entry):
            authToken = entry['token']
            
        return authToken
    
    
    
    # Gets and returns the auth token for the specified clientID
    # from the token collection. Returns None if not found.
    #
    # PARAMETERS:
    #   clientID: clientID with which the token was stored
    # RETURNS:
    #   authToken: { 'clientID': <string>, 'value': <string/byte string> }
    #       NONE if not found
    #
    def getAuthTokenForClientID(self, clientID):
        
        # Initialize authToken to None
        authToken = None
        
        # Find entry for client ID
        entry = self.getDataForClientID(clientID)
    
        # Make sure at least one entry was found
        if (entry):
            authToken = entry['token']
            
        return authToken
    
    

        
# Database helper class for handling the CryptoTicker database
# and information, providing convenient update and read functions
class CryptoTickerMongoHelper():
    
    # Constructor class for instantiating a CryptoTickerMongoHelper
    # Creates a client to connect to the MongoDB and saves all 
    # currency pairs supplied by parameter
    #
    # PARAMETERS:
    #   currencyPairs: array of CurrencyPairs string constants from Exchanges.CurrencyPairs
    #
    
    # Define db name as class variable 
    _TICKER_DB_NAME = "CryptoTickers"
    
    # Define expected keys for each entry as a class variable
    _EXPECTED_PRICE_KEYS = ['price', 'best_bid', 'exchange', 'time', 'best_ask', 'high_24h', 'currencyPair', 'volume_24h', 'low_24h']
    
    
    # Constructor for creating an instance of CryptoTickerMongoHelper
    # Initializes a connection to the MongoDB server 
    #
    # PAREMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    #
    def __init__(self, currencyPairs):
        
        # Initialize empty currency pairs
        self.currencyPairs = []

        # Check all exchanges
        for exchange in Exchanges:
            
            # Check all currency pairs
            for currencyPair in currencyPairs:
            
                # Make sure currency pair is supported by exchange
                if (currencyPair in Exchanges[exchange]['currencyPairs']):
                    
                    # Make sure not adding duplicate to currency pairs
                    if not (currencyPair in self.currencyPairs):
                        self.currencyPairs.append(currencyPair)
        
        # Make sure at least one currency pair is added 
        if (len(self.currencyPairs) == 0):
            raise Exception("No acceptable currency pairs found for CryptoTickerMongoHelper")
        
        # Initialize MongoClient
        self._client = MongoClient(_MONGO_HOST, _MONGO_PORT)

        # Get the database from mongo
        self._db = self._client[self._TICKER_DB_NAME];
                                  
    
        
    # Adds a new price entry to the CryptoTicker collection. Entry 
    # provides the data and includes the currency pair for which
    # the new price is to be added.
    #
    # PARAMETERS:
    #   entry: {} dict object with entry keys
    #
    def addPriceEntry(self, entry):
     
        # Make sure expected price keys are present
        if Safe.keysInDict(entry, self._EXPECTED_PRICE_KEYS):
    
            # Get currency pair
            currencyPair = entry['currencyPair']

            # Entry in correct collection
            self._db[currencyPair].insert_one(entry)
        
        
    # Gets the last N price updates for each currencyPair
    # by querying the database and skipping the rest
    # 
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    #   N: integer defining the last number of prices to fetch
    #
    def getLastNPrices(self, currencyPairs, N):
        
        # Initialize empty prices dictionary
        prices = {}
        
        # Performance metrics
        startTime = time.time()
        
        # Get all names for collections (equal to currency pair names)
        collectionNames = self._db.collection_names()
        
        # Iterate through all supplied currency pairs
        for currencyPair in currencyPairs:
            
            # Make sure currency pair is present in collections
            if (currencyPair in collectionNames):
                
                # Get collection for currency pair
                collection = self._db[currencyPair]
                
                # Get last N prices and add to prices object
                prices[currencyPair] = list(collection.find().skip(collection.count() - N))

                # For each element
                for element in prices[currencyPair] :
                    
                    # Remove mongo id before returing
                    del element["_id"]
                
        # Performance metrics logging
        print("Got last {0} prices for {1} currencies in {2} seconds.".format(N, len(currencyPairs), time.time()-startTime))
                
        return prices
                
    # Gets prices for the last number seconds provided
    # as a parameter for the currency pairs supplied
    #
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    #   seconds: integer defining the number of seconds to look back in time for prices
    #
    def getLastSecondsPrices(self, currencyPairs, seconds):
        
        # Intialize empty prices dict
        prices = {}
        
        # Get existing collection names
        collectionNames = self._db.collection_names()
        
        # Get current time and subtract lookback seconds for start time
        currentTime = time.time()
        startTime = currentTime-seconds
        
        # Iterate through each currency pair
        for currencyPair in currencyPairs:
            
            # Make sure a collection with the name exists
            if currencyPair in collectionNames:
        
                # Get the collection
                collection = self._db[currencyPair]
                
                # Return items in defined time range
                prices[currencyPair] = collection.find({"time": {'$gt': startTime, '$lt': currentTime}})

        # Performance metrics logging
        print("Got prices for {0} currencies in the last {1} seconds in {2} seconds.".format(len(currencyPairs), seconds, time.time()-startTime))
        
        return prices
            
                          
    # Returns an array of the last price for the specified
    # currencies provided as a parameter
    #
    # PARAMETERS:
    #   currencyPairs: [] array of string constants defined in Databases.CurrencyPairs
    def getLastPrice(self, currencyPairs):
        
        # Initialize empty prices dict
        prices = {}
        
        # Fetch the last price using built-in function
        lastPrices = self.getLastNPrices(currencyPairs, 1)
        
        # Convert the dict of arrays into a dict of a single dict by iterating
        for currencyPair, data in lastPrices.items():
            
            # Only one data entry, get first one
            prices[currencyPair] = {
                'currencyPair': currencyPair,
                'price': float(data[0]['price']),
                'time': data[0]['time'],
                'exchange': data[0]['exchange'],
                'low_24h': float(data[0]['low_24h']),
                'high_24h': float(data[0]['high_24h']),
                'volume_24h': float(data[0]['volume_24h'])
            }
        
        return prices
    
        