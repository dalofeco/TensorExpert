'''
Accounts.py by Dalofeco

The Account class models a generic account type. It is subclassed
by the AdminAccount and UserAccount classes within this file. Each
account contains its own wallet, and are authenticated by the Authenticator.

    NOTE: Accounts are designed to be exclusively accessed through 
          an AccountManager instance, never directly.

March 2018
'''

from Accounts.Wallet import Wallet
from utils import Safe

class Account():
    
    # Details every account should have
    EXPECTED_ACCOUNT_DETAILS = ["username", "name", "lastName", "email", "walletName", "wallet"]
    EXPECTED_NEW_ACCOUNT_DETAILS = ["username", "name", "lastName", "email"]
    
    # Constructor method creates an instance of Account
    #
    # PARAMETERS:
    #   accountDetails: { keys in Account.EXPECTED_ACCOUNT_DETAILS 
    #
    def __init__(self, accountDetails):
        
        # Make sure all details are specified
        if not (Safe.keysInDict(accountDetails, self.EXPECTED_ACCOUNT_DETAILS)):
            raise Exception("Insufficient details provided to new Account()")
        
        # Set all account details
        self.username = accountDetails['username']
        self.name = accountDetails['name']
        self.lastName = accountDetails['lastName']
        self.email = accountDetails['email']
        self.walletName = accountDetails['walletName']
        self.wallet = Wallet(accountDetails['wallet'])
        
     
    # Constructor method creates a new instance of Account
    #
    # PARAMETERS:
    #   accountDetails: { keys in Account.EXPECTED_ACCOUNT_DETAILS 
    #
    def newAccount(self, accountDetails):
        
        # Make sure all details are specified
        if not (Safe.keysInDict(accountDetails, self.EXPECTED_ACCOUNT_DETAILS)):
            raise Exception("Insufficient details provided to new Account()")
        
        # Set all account details
        self.username = accountDetails['username']
        self.name = accountDetails['name']
        self.lastName = accountDetails['lastName']
        self.email = accountDetails['email']
        self.walletName = "Default"
        self.wallet = Wallet()
        
        
    # Adds a new tx to the wallet
    #
    # Parameters:
    #   txData: {}
    # Returns:
    #   success: <boolean>
    #
    def addTransaction(self, txData):
        
        # Add a new transaction
        return self.wallet.addTransaction(txData)
    
    def loadFromCSVData(self, csvData):
        self.wallet.loadTransactionsFromCSV(csvData);
        
        
        
    # Get wallet balance and return
    #
    # Returns:
    #   balances: { 'BTC': 10.2, 'ETH': 15.2, ... }
    #    
    def getWalletBalances(self):
        return self.wallet.getBalances()
    
    def exportWalletInfo(self):
        return self.wallet.export();
        
        
    # Get wallet transactions and return them
    #
    # Returns:
    #   transactions: [ { <transaction> } ]
    #    
    def getWalletTransactions(self):
        return self.wallet.exportTransactions()
    
    
    # Get the latest prices from wallet and return
    #
    # Returns:
    #   latestPrices: {'BTC-USD': 10000, ... }
    #    
    def getWalletLatestPrices(self):
        return self.wallet.getLatestPriceFromJSON()
        
        
    # Exports the account details into a dictionary format 
    #
    # Returns:
    #   accountDetails: { keys in Account.EXPECTED_ACCOUNT_DETAILS }
    #    
    def export(self):
        
        # Generate dict with account details
        accountDetails = {
            'username': self.username,
            'name': self.name,
            'lastName': self.lastName,
            'email': self.email,
            'walletName': self.walletName,
            'wallet': self.wallet.export()
        }
        
        # Aaand return it
        return accountDetails
        
        
    
   
        
        
    