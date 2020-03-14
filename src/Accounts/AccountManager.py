'''
AccountManager.py by Dalofeco

The AccountManager class manages multiple instances of an Account for the server. 

March 2018
'''

from Accounts.Accounts import Account
from Authenticator.Authenticator import Authenticator
from Databases.MongoDB.AccountsMongoHelper import AccountsMongoHelper
from utils import Safe


class AccountManager:
        
    # Constructor to create an instance of an account manager
    def __init__(self):
        
        # Create an authenticator
        self.authenticator = Authenticator()
        
        # Create the account mongo helper for database access
        self.accountsMongoHelper = AccountsMongoHelper()
        
        # Initialize empty accounts dict storing accounts by username
        self.accounts = {}
    
    # Create a new account based on the given account details
    # adding information to accounts database and local accounts
    # 
    # PARAMETERS:
    #   accountDetails: { <keys in Account.EXPECTED_ACCOUNT_DETAILS> }
    # RETURNS:
    #   success: <boolean> - holding success value for creation of account
    #
    async def createNewAccount(self, accountDetails):
        
        # Initialize success to False
        success = False
        
        # Make sure all details are specified
        if not (Safe.keysInDict(accountDetails, Account.EXPECTED_NEW_ACCOUNT_DETAILS)):
            raise Exception("Insufficient details provided to createNewAccount()")
        
        # Make sure username not already taken
        if not (await self.accountsMongoHelper.getAccountForUsername(accountDetails['username'])):
            
            # If the database accepts and enters the data
            if await self.accountsMongoHelper.addAccount(accountDetails):
            
                # Mark success
                success = True
        
        # Return success value
        return success
    
    # Create a new transaction based on the provided details
    # adding information to the specified account username
    # 
    # PARAMETERS:
    #   txDetails: { <keys in Transaction.NEW_TX_DETAILS> }
    # RETURNS:
    #   success: <boolean> - holding success value for creation of tx
    #
    async def createNewTransaction(self, username, txDetails):
        
        # Initialize success to false
        success = False
        
        # Get account data and add a new transaction
        account = await self._getAccount(username)
        
        # Add new transaction to account
        if await account.addTransaction(txDetails):
            
            # Export new account details
            newAccountDetails = account.export()

            # Update the account in the database
            if await self.accountsMongoHelper.updateAccount(newAccountDetails):
                success = True
            
        return success
    
    # Adds CSV file data to transactions in wallet for specified
    # user account
    #
    # PARAMETERS:
    #   username: <string> - contains username
    #   csvData: <string> - csv file data
    #
    # RETURNS:
    #   success: <boolean>
    #
    async def addCSVTransactions(self, username, csvData):
        
        success = False
        
        account = await self._getAccount(username)
        if account:
            account.loadFromCSVData(csvData)
        
            # Update account details in DB
            if await self.accountsMongoHelper.updateAccount(account.export()):
                success = True
    
        return success
    
    # Gets and returns the dict data for the account 
    # related to the username provided
    #
    # PARAMETERS:
    #   username: <string>
    # RETURNS:
    #   accountData: { <keys in Account.EXPECTED_ACCOUNT_DETAILS }
    #       NONE if not found
    #
    async def getAccountData(self, username):
        
        # Get account object, export it into dict, and return
        return await self._getAccount(username).export()
        
    # Gets the balances for the specified username belonging to 
    # an account and returns them as a dict
    #
    # PARAMETERS:
    #   username: <string> - containing username value
    # RETURNS:
    #   balances: {'BTC': 1.0, 'ETH': 2.0, ... } - dict of balances data
    #
    async def getAccountBalances(self, username):
        
        # Get account wallet balances and return
        return await self._getAccount(username).getWalletBalances()
    
    async def getAccountWalletInfo(self, username):
        
        return await self._getAccount(username).exportWalletInfo()
    
    # Gets the transactions for the specified username belonging to
    # an account and returns them as an array of dicts
    #
    # PARAMETERS:
    #   username: <string> - containing username value
    # RETURNS:
    #   transactions: [ {<transaction>} ] - array of transaction dicts
    #
    async def getAccountTransactions(self, username):
        
        # Get account wallet transactions and return
        return await self._getAccount(username).getWalletTransactions()
    
    # Gets the latest prices for the specified username's wallet assets
    # of an account and returns them as a dict
    #
    # PARAMETERS:
    #   username: <string> - containing username value
    # RETURNS:
    #   latestPrices: {'BTC-USD': 8200.0, 'ETH-USD': 600.0, ... } - dict of latest prices data
    #
    async def getAccountLatestPrices(self, username):
        
        # Get account wallet transactions and return
        return await self._getAccount(username).getWalletLatestPrices()
        
    # Gets and returns the Account object for the  
    # username associated with it
    #
    # PARAMETERS:
    #   username: <string>
    # RETURNS:
    #   account: <Account> - Account object
    #       NONE if not found
    #
    async def _getAccount(self, username):
        
        # Initialize account to None
        account = None
        
        # Try to get account from db
        accountData = await self.accountsMongoHelper.getAccountForUsername(username)
        
        # Try to construct new account
        account = Account(accountData)
            
        return account