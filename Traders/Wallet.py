'''
Wallet.py by Dalofeco

The Wallet class manages a series of transactions made 
by a single Trader, providing convinience functions for 
batch management of loaded transactions. 

March 2018
'''

import os, sys
import time, datetime
import csv

from utils import Safe
from Traders.Transaction import Transaction

# Wallet manages a series of transactions and balances, usually for a Trader
class Wallet():
    
    # Constructor
    def __init__(self, walletName, loadFile=None):
        
        # Define wallet name
        self.name = walletName
        
        # Initialize transactions array and balance
        self.transactions = []
        self.balances = {}
        self.latestPrices = {}
        self.profitUSD = 0
        
        # If load file specified, load transactions from file
        if (loadFile):
            self.loadTransactionsFromCSV(loadFile)
            self.refreshBalance()
            
    
    # Adds a transaction to wallet transactions
    def addTransaction(self, transaction):
        
        # Make sure transaction is of right type
        if (not transaction is Transaction):
            raise Exception("Invalid type for Transaction passed to addTransaction()")
            sys.exit()
        
        # Append transaction to transactions array
        self.transactions.append(transaction)
            
    # Fetches the latest prices for the currencies in wallet
    def getLatestPrices(self):
        self.latestPrices = {"ETH": 800.0, "BTC": 9800.0, "LTC": 200.0, "USD": 1.0, "BLT": 0.6}
            
    # Returns an array of transactions
    def loadTransactionsFromCSV(self, filename):

        # Make sure file exists
        if not os.path.exists(filename):
            raise FileNotFoundError("File provided to load from csv does not exist.")
            sys.exit()

        # Open the file 
        with open(filename, 'r') as csvFile:
            
            self.transactions = []

            # Read each line as dict object with keys as first row headers
            reader = csv.DictReader(csvFile)

            # Count line numbers
            lineNumber = 1

            # Iterate through every line in csv file 
            for line in reader:

                # Make sure expected keys are in line dict
                if (Safe.keysInDict(line, Transaction.EXPECTED_KEYS)):

                    # Add new transaction with details to class transactions array
                    self.transactions.append(Transaction(line))

                # Not all expected values, print msg
                else:
                    print("Did not find all keys, ignoring line #{0}", lineNumber)

                # Update line number counter
                lineNumber += 1

            # Close the csvFile
            csvFile.close()
    
    # Updates the balances from all transactions
    def refreshBalance(self):
        
        # Define new balances dict
        newBalances = {}
        
        # For each transaction
        for transaction in self.transactions:
            
            # Get pair and base currency in uppercase
            pairCurrency = transaction.pairCurrency.upper()
            baseCurrency = transaction.baseCurrency.upper()
            
            # Update or create pair currency entry
            if pairCurrency in newBalances:
                newBalances[pairCurrency] += transaction.amount 
            else:
                newBalances[pairCurrency] = transaction.amount
                
            # Update or create base currency entry
            if baseCurrency in newBalances:
                newBalances[baseCurrency] -= transaction.baseCost
            else:
                newBalances[baseCurrency] = -transaction.baseCost
                
        self.balances = newBalances
        self.refreshProfit()
        
    # Gets the latest prices and calculates the usd value into self.usdValue
    def refreshProfit(self):
        
        profitUSD = 0
        portfolioValue = 0
        
        # Fetch the latest prices for each currency in wallet to usd
        self.getLatestPrices()
        
        # For each currency and their balance
        for currency, balance in self.balances.items():
            
            currency = currency.upper()
            
            # Make sure currency is in latest prices
            if not (currency in self.latestPrices):
                print("Latest price for {} not found.", currency)
            else:
                # Update local usd value
                profitUSD += balance * self.latestPrices[currency]
                
                if (currency != "USD"):
                    portfolioValue += balance*self.latestPrices[currency]
                
        self.profitUSD = profitUSD
        self.portfolioValue = portfolioValue
        
    # Returns Wallet data in object JSON friendly format
    def getWalletData(self):
        
        data = {}
        
        data['name'] = self.name
        data['value'] = self.portfolioValue
        data['profitUSD'] = self.profitUSD
        data['balances'] = {}
        for currency, balance in self.balances.items():
            data['balances'][currency] = balance
        data['txCount'] = len(self.transactions)
        
        return data
    
    # Exports all transactions to array of dicts (JSON friendly)
    def exportTransactions(self):
        
        transactionData = []
        
        for transaction in self.transactions:
            transactionData.append(transaction.export())
            
        return transactionData
        
    def output(self):
        
        print("Outputting Contents of Wallet {}".format(self.name))
        print("Portfolio Value: ${} USD".format(self.portfolioValue))
        print("Profit/Loss: ${} USD".format(self.profitUSD))
        
        for currency, balance in self.balances.items():
            print(currency + " Balance:{}".format(balance))
            
        print("Transaction Count:", len(self.transactions))
                
            