'''
Authenticator.py by Dalofeco

Authenticator.py provides the Authenticator class for managing 
system user authentication, using an AuthMongoHelper for account
data storage and retrieval.

March 2018
'''

import os
import base64
import hashlib

from Databases.MongoDB.AuthMongoHelper import AuthMongoHelper
from utils.Logger import Logger
from utils import Safe


# Authenticator class responsible for all user authentication 
class Authenticator:
    
    # Define class variable constants
    _USERNAME_MAX_LENGTH = 20
    _PASSWORD_MAX_LENGTH = 30
    _CLIENT_ID_LENGTH = 16
    _AUTH_TOKEN_LENGTH = 64 
    _SALT_LENGTH = 64
    
    # Expected values for credentials entries
    _EXPECTED_CREDENTIAL_KEYS = ['clientID', 'credentials', 'salt']
    _EXPECTED_TOKEN_KEYS = ['clientID', 'value']
    
    # Constructor for initializing an instance of Authenticator
    # Defines the instance authMongoHelper for DB operations
    #
    def __init__(self):
        
        # Define mongo helper for db access
        self.authMongoHelper = AuthMongoHelper()

        self.LOGGER = Logger("Authenticator")
        
    # Attempts to match the given credentials for the clientID to the existing
    # entry for authentication. Should be called for logging into the system.  
    #
    # PARAMETERS:
    #   rawCredentials: {'username': 'username', 'password': 'password'}
    # RETURNS: (tuple)
    #   ( authToken: <string/byte string> - holding token value
    #     clientID: <string> - holding client ID )
    #       NONE if client fails authentication
    # 
    async def authenticateCredentials(self, rawCredentials):
        
        authToken = None
        clientID = None

        # Make sure all expected keys are in credentials
        if Safe.keysInDict(rawCredentials, ['username', 'password']):

            # Get the username
            username = rawCredentials['username']

            # Get the credentials
            credentials = await self.authMongoHelper.getDataForUsername(username)

            # Make sure credentials entry was returned
            if credentials:

                # Make sure credentials has all expected values
                if not (Safe.keysInDict(credentials, self._EXPECTED_CREDENTIAL_KEYS)):
                    self.LOGGER.logError("Credentials loaded from mongo helper does not have all expected keys!")
                    raise Exception("Credentials loaded from mongo helper does not have all expected keys!")

                # Hash the supplied password with the stored salt
                suppliedHash = self._hashCredentials(rawCredentials['password'], credentials['salt'])

                # Make sure hashes match
                if suppliedHash['hash'] == credentials['credentials']:

                    # Get clientID
                    clientID = credentials['clientID']

                    # Generate auth token and store for returning
                    authToken = await self._generateAuthToken(credentials['clientID'])
                
                else:
                    self.LOGGER.log("Invalid login!")
            else:
                self.LOGGER.log("User is not registered. Username not found.")
                
        return authToken, clientID

    # Attempts to match the given authToken for the clientID to the existing
    # entry for authentication. Should be called to authenticate requests.
    #
    # PARAMETERS:
    #   authToken: <string> - with token value
    #   clientID: <string> - with id under which token is stored 
    # RETURNS:
    #   authenticated: <string> containing the username who successfully authenticated 
    #
    async def authenticateToken(self, authToken, clientID):
    
        # Initialize authenticated state to false
        authenticated = False
    
        # Make sure non null and token is expected length
        if authToken and clientID and len(authToken) == self._AUTH_TOKEN_LENGTH:

            # Fetch data for client ID
            clientData = await self.authMongoHelper.getDataForClientID(clientID)

            # Make sure all expected values are present
            if clientData and Safe.keysInDict(clientData, ['token', 'username']):

                # Get the token stored from client data
                storedToken = clientData['token']

                # Compare tokens 
                if storedToken == authToken:

                    # Mark as authenticated
                    authenticated = clientData['username']

                else:
                    self.LOGGER.log("authenticateToken(): Different tokens! ({}) vs ({})".format(storedToken, authToken))
            # Invalid client id
            else:
                self.LOGGER.log("authenticateToken(): Invalid client id supplied.")

        # Debugging: Token length mismatch
        else:
            self.LOGGER.log("authenticateToken(): Token length mismatch!")
            
        # Returns authenticated username
        return authenticated

    # Deauthenticates a token by removing it from database
    #
    # PARAMETERS:
    #   clientID: <string> - containing clientID whose client token to remove
    #
    async def deauthToken(self, clientID):
        
        # Unregister the token on the database
        await self.authMongoHelper.unregisterAuthToken(clientID)

    # Registers new credentials to the database, storing them securely 
    # password cryptographic hash functions. (NEW ENTRIES ONLY)
    #
    # PARAMETERS:
    #   credentials: { <keys in self._EXPECTED_CREDENTIAL_KEYS> }
    #   password: <string> containing password
    # RETURNS:
    #   clientID: unique string for client
    #
    async def registerCredentials(self, credentials):
        
        # Make sure all expected values for credentials are present
        if not (Safe.keysInDict(credentials, ['username', 'password'])):
            raise Exception("Credentials does not contain necessary info.")
        
        # Hash credentials
        hashedCredentials = self._hashCredentials(credentials['password'])
        
        # Generate a new client ID for new user
        clientID = await self._generateClientID()
        
        # Generate the full credentials object to be by mongo helper
        fullCredentials = {
            "username": credentials['username'],
            "credentials": hashedCredentials['hash'],
            "salt": hashedCredentials['salt'],
            "clientID": clientID,
            "token": ""
        }
        
        # Register the new set of credentials to clientID
        await self.authMongoHelper.registerCredentials(fullCredentials)
        
        return clientID
    
    # Unregisters credentials from the database and deletes entries (DELETE)
    #
    # PARAMETERS:
    #   clientID: <string> - unique string for client
    # RETURNS:
    #   success: <boolean>
    #
    async def unregisterCredentials(self, clientID):
        
        # Register the new set of credentials to clientID
        return await self.authMongoHelper.unregisterCredentials(clientID)
        
    # Updates credentials for existing client to the database, storing them
    # securely using password cryptographic hash functions. (OVERWRITE) 
    #
    # PARAMETERS:
    #   credentials: { 'username': usernome, 'password': passward }
    #   oldCredentials: { 'username': usernome, 'password': passward }
    #
    async def updateCredentials(self, credentials, oldCredentials):
        
        if not (Safe.keysInDict(credentials, ['username', 'password'])):
            self.LOGGER.logError("Credentials does not contain necessary info.")
            raise Exception("Credentials does not contain necessary info.")

        # Hash credentials
        hashedCredentials = self._hashCredentials(credentials['password'])
        
        # Get user ID from supplied credentials
        userID = credentials['username']
    
    # Generates an auth token for the supplied clientID 
    # and registers it to the database associating the clientID
    # 
    # PARAMETERS:
    #   clientID: string with clientID to create token for
    # RETURNS:
    #   authToken: <string> value of token
    #
    async def _generateAuthToken(self, clientID):
                    
        # Generate token of defined bytes and convert into b64 string
        tokenValue = base64.b64encode(os.urandom(self._AUTH_TOKEN_LENGTH - 16)).decode()
        
        # Register the auth token to the database
        await self.authMongoHelper.registerAuthToken(tokenValue, clientID)

        return tokenValue
    
    # Provides a secure cryptographic hashing of user credentials
    # by using the built-in hashlib.pbkdf2_hmac function on the
    # password and the provided/generated salt.
    #
    # PARAMETERS:
    #   credentials: {'username': username, 'password': password}
    #   salt: 64 byte optional salt value (only specify when validating)
    # RETURNS:
    #   hashedCredentials: { 'hash': <hash>, 'salt': <salt> }
    #
    def _hashCredentials(self, credentials, salt=None):

        # Initialize return value to None
        hashedCredentials = None
        
        # Make sure credentials is string as expected
        if isinstance(credentials, str):
            
            # Generate 64 byte salt only if salt not pre-defined
            if not salt:
                salt = base64.b64encode(os.urandom(self._SALT_LENGTH-16)).decode()
        
            # `SHA-512 used as pseudorandom function for pbkdf2_hmac hash`
        
            # Generate hash with 1024 iterations
            credentialsHashBytes = hashlib.pbkdf2_hmac('sha512', credentials.encode(), salt.encode(), 1024)
            
            # Convert into b64 string
            credentialsHash = base64.b64encode(credentialsHashBytes).decode()
        
            # Create credentials object with hash and salt
            hashedCredentials = {
                "hash": credentialsHash,
                "salt": salt
            }
        
        return hashedCredentials
        
    # Generates a new, unique client ID and returns it
    #
    async def _generateClientID(self):
        
        # Init newID to None
        newID = None
        
        # Set the ID to not unique until proven otherwise
        unique = False
        
        # While the ID is not unique
        while not unique:
            
            # Generate a new random ID of defined length
            newID = base64.b64encode(os.urandom(self._CLIENT_ID_LENGTH)).decode()
        
            # Make sure not already present in auth tables
            if not (await self.authMongoHelper.getDataForClientID(newID)):
                unique = True
                
        return newID
