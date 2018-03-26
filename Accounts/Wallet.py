'''
Wallet.py by Dalofeco

The Wallet class manages a series of transactions made 
by a single Trader, providing convinience functions for 
batch management of loaded transactions. 

March 2018
'''

import os, sys
import time, datetime
import csv, json
import re

from utils import Safe
from Accounts.Transaction import Transaction
from Databases.MongoHelper import CryptoTickerMongoHelper

# Wallet manages a series of transactions and balances, usually for a Trader
class Wallet():
    
    # Define expected data to load from
    EXPECTED_WALLET_KEYS = ["name", "transactions", "balances", "profitUSD", "value", "txCount"]
    
    # Constructor
    def __init__(self, walletData=None):
        
        # Define empty before filled by other methods
        self.currencyPairs = []
        self.latestPrices = {}
        self.transactions = []

        
        # If data is specified, load from defined data
        if (walletData and Safe.keysInDict(walletData, self.EXPECTED_WALLET_KEYS)):
            
            # Get data from saved instance dict
            self.name = walletData['name']
            self.balances = walletData['balances'];
            self.portfolioValue = walletData['value']
            self.txCount = walletData['txCount']
            self.profitUSD = walletData['profitUSD']
            
            # Create objects for transactions and append to wallet txs
            for transaction in walletData['transactions']:
                self.transactions.append(Transaction(transaction))
            
        # Initialize as a new wallet
        else:
            self.name = "New Wallet"
            self.balances = {}
            self.portfolioValue = 0
            self.txCount = 0
            self.profitUSD = 0
        
        # refresh all values
        self.refresh();

    
    # Adds a transaction to wallet transactions
    def addTransaction(self, txData):
        
        # Make sure keys are present
        if not (Safe.keysInDict(txData, Transaction.EXPECTED_KEYS)):
            print("Incomplete data request")
            return False
        
        # Create the new tx
        newTransaction = Transaction(txData)
        
        # Append transaction to transactions array
        self.transactions.append(newTransaction)
        
        return True
    
            
    # Fetches the latest prices for the currency pairs
    def getLatestPrice(self):
        
        # Initialize mongo helper
        mongoHelper = CryptoTickerMongoHelper(self.currencyPairs)
        
        # Fetch latest prices
        self.latestPrices = mongoHelper.getLastPrice(self.currencyPairs)
        
        return self.latestPrices
    
    # Gets latest prices from cached JSON files and returns them            
    def getLatestPriceFromJSON(self):

        # Define the path and get the available ticker json files
        path = "WebInterface/tickers/"
        filenames = os.listdir(path)
        
        # Iterate through all file names
        for filename in filenames:
            
            # For each currency pair supplied
            for currencyPair in self.currencyPairs:

                # Build regex string using re.escape to avoid special chars
                regexString = r'\w+-' + re.escape(currencyPair) + re.escape(".json")
            
                # Check that the currency pair matches the file
                if (re.match(regexString, filename)): 
                    
                    # Open the JSON file and load the ticker data
                    with open(path + filename, "r") as readFile:

                        # NOTE: PRICES FROM DIFFERENT EXCHANGES OVERWRITE EACH OTHER
                        
                        # Add price data for currency pair onto latest prices dict
                        self.latestPrices[currencyPair] = json.loads(readFile.read())

        return self.latestPrices
    
    
    # Load from file
    def load(self, filename):
        # Load transactions
        self.loadTransactionsFromCSV(filename)
        self.refresh()
        
    def refresh(self):
        # Refresh balance from transactions
        self.refreshBalance()
        
        # Get latest prices from JSON (quick)
        self.getLatestPriceFromJSON()
        
        print(self.latestPrices)
        
        # Recalculate profit/cost and value using new balance and prices
        self.refreshProfit()
    
    # Returns an array of transactions
    def loadTransactionsFromCSV(self, filename):

        # Make sure file exists
        if not os.path.exists(filename):
            raise FileNotFoundError("File provided to load from csv does not exist.")
            sys.exit()

        # Open the file 
        with open(filename, 'r') as csvFile:
            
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
            pairCurrency = transaction.currency.upper()
            baseCurrency = transaction.baseCurrency.upper()
            
            # Update or create pair currency entry
            if pairCurrency in newBalances:
                newBalances[pairCurrency] += float(transaction.amount) 
            else:
                newBalances[pairCurrency] = float(transaction.amount)
                
            # Update or create base currency entry
            if baseCurrency in newBalances:
                newBalances[baseCurrency] -= float(transaction.baseCost)
            else:
                newBalances[baseCurrency] = float(-transaction.baseCost)
                
            # Store currency pair
            self.currencyPairs.append(pairCurrency.upper() + "-" + baseCurrency.upper())
                
        self.balances = newBalances
        
        
    # Gets the latest prices and calculates the usd value into self.usdValue
    def refreshProfit(self):
        
        profitUSD = 0
        portfolioValue = 0
        
        if (len(self.transactions) == 0):
            return;
        
        # For each currency and their balance
        for currency, balance in self.balances.items():
            
            currency = currency.upper()
            
            # If it's dollars, just add to profit
            if (currency == "USD"):
                profitUSD += float(balance)
                
            else:
                # Make sure currency is in latest prices
                for currencyPair, currencyData in self.latestPrices.items():

                    # Generate the pair string with base pairs for the currency
                    usdPair = currency + "-USD"
                    btcPair = currency + "-BTC"
                    ethPair = currency + "-ETH"

                    # Check if USD Base Pair
                    if (usdPair == currencyPair):
                        
                        # Update porfolio usd value
                        portfolioValue += float(balance) * float(currencyData['price'])

                    # Check if BTC base pair
                    elif (btcPair == currencyPair):

                        # Convert btc income to dollar for usd profit and value
                        portfolioValue += float(self.latestPrices['BTC-USD']['price']) * float(balance) * float(currencyData['price'])


                    # Check if ETH base pair
                    elif (ethPair == currencyPair):

                        # Convert eth income to dollar for usd profit and value
                        portfolioValue += float(self.latestPrices['ETH-USD']['price']) * float(balance) * float(currencyData['price'])

                    
                    
        # Once done, save as class variables
        self.profitUSD = profitUSD
        self.portfolioValue = portfolioValue
        
        
    # Returns Wallet data in object JSON friendly format
    def export(self):
        
        data = {}
        
        data['name'] = self.name
        data['value'] = self.portfolioValue
        data['profitUSD'] = self.profitUSD
        data['balances'] = {}
        for currency, balance in self.balances.items():
            data['balances'][currency] = balance
        data['txCount'] = len(self.transactions)
        data['transactions'] = []
        for transaction in self.transactions:
            data['transactions'].append(transaction.export())
        
        return data
    
    # Convinience getter function
    def getBalances(self):
        return self.balances
    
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
                
            