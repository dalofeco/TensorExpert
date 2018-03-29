'''
AccountsMongoHelper.py by Dalofeco

The AccountsMongoHelper class provides helper classes for accessing data stored
within the Accounts MongoDB instance.

March 2018
'''

import time, sys
from pymongo import MongoClient
from Databases.Exchanges import Exchanges  
from Databases.MongoHelper import MongoHelper
from utils import Safe

# Database helper for AccountManager class
class AccountsMongoHelper(MongoHelper):
    
    # Details every account should have
    EXPECTED_ACCOUNT_DETAILS = ["username", "name", "lastName", "email", "walletName"]
    
    # Define DB related class constants
    _ACCOUNTS_DB_NAME = "Accounts"
    _ACCOUNT_DATA_COLLECTION_NAME ="AccountData" 

    # Constructor builds an instance of AccountsMongoHelper
    # and connects it to the database
    def __init__(self):
        
        # Initialize MongoClient
        self._client = MongoClient(self.MONGO_HOST, self.MONGO_PORT)
        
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

     