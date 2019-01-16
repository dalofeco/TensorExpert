'''
MongoHelper.py by Dalofeco

The MongoHelper class provides helper classes for accessing data stored
within the MongoDB instance. Contains Auth and CryptoTicker helpers, for
managing authentication and price ticker data respectively.


'''

import time, sys
from Constants.Exchanges import Exchanges
from Databases.MongoHelper import MongoHelper
from utils import Safe
                
# Database helper for Authenticator class 
class AuthMongoHelper(MongoHelper):

    # Define DB related class constants 
    _ACCOUNTS_DB_NAME = "Accounts"
    _AUTH_COLLECTION_NAME = "Authentication"
    _EXPECTED_CREDENTIAL_KEYS = ["username", "clientID", "credentials", "salt", "token"]
    
    # Constructor
    def __init__(self):
        
        # Connect the database and define:
        self.connectDatabase(self._ACCOUNTS_DB_NAME, self._AUTH_COLLECTION_NAME)
        #   self.client
        #   self.db
        #   self.collection
        
        # Create index for client ID for performant queries
        #self.collection.createIndex("clientID", 1)
        
    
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
            credentialsCursor = self.collection.find_one(query)

            # Make sure no entry was found
            if not (credentialsCursor):

                # Store the credentials
                self.collection.insert_one(credentials)
                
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
        result = self.collection.delete_one({'clientID': clientID})
        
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
            credentialsEntry = self.collection.find({'clientID': clientID}).limit(1)
                
            # Make sure the entry was found
            if (credentialsEntry):
                    
                # Replace it with the new credentials information
                self.collection.find_one_and_replace({'clientID': clientID}, credentials)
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
        credentialEntry = self.collection.find_one({'clientID': clientID})

        # Verify that an entry was found
        if (credentialEntry):
            
            # Set the new token value
            credentialEntry['token'] = authToken
        
            # Find it and replace it
            self.collection.find_one_and_replace({'clientID': clientID}, credentialEntry)
            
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
        credentialEntry = self.collection.find_one({'clientID': clientID})

        # Verify that an entry was found
        if (credentialEntry):
            
            # Set the new token value
            credentialEntry['token'] = ""
        
            # Find it and replace it
            self.collection.find_one_and_replace({'clientID': clientID}, credentialEntry)
            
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
            accountEntry = self.collection.find_one({'clientID': clientID})
            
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
            accountEntry = self.collection.find_one({'username': username })
            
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
    
    
