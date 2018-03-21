'''
Transaction.py by Dalofeco

The Transaction class models a single transaction made by a Trader. 

March 2018
'''

from Databases import Exchanges
from utils import Safe
import csv

class Transaction():
    
    # Define expected keys
    EXPECTED_KEYS = ["Time", "Currency Pair", "Base Currency",
                        "Pair Price", "Base USD Value", "Pair USD Price",
                        "Side", "Amount", "Fee", "Base Cost", "USD Cost", "Exchange"]
    
    # Constructor (data must have all keys)
    def __init__(self, data):
        
        # Make sure all expected keys are present
        if (Safe.keysInDict(data, self.EXPECTED_KEYS)):    
            
            self.time = data['Time']
            self.pairCurrency = data['Currency Pair']
            self.baseCurrency = data['Base Currency']
            self.pairPrice = float(data['Pair Price'])
            self.baseUSDValue = float(data['Base USD Value'])
            self.pairUSDPrice = float(data['Pair USD Price'])
            self.side = data['Side']
            self.amount = float(data['Amount'])
            self.fee = float(data['Fee'])
            self.baseCost = float(data['Base Cost'])
            self.usdCost = float(data['USD Cost'])
            self.exchange = data['Exchange']

        else:
            raise Exception("Did not find expected keys for new transaction")
            sys.exit()
            
    # Export data in JSON friendly dict format
    def export(self):
        
        data = {}
        data['time'] = self.time
        data['pairCurrency'] = self.pairCurrency
        data['baseCurrency'] = self.baseCurrency
        data['pairPrice'] = self.pairPrice
        data['baseUSDValue'] = self.baseUSDValue
        data['pairUSDPrice'] = self.pairUSDPrice
        data['side'] = self.side
        data['amount'] = self.amount
        data['fee'] = self.fee
        data['baseCost'] = self.baseCost
        data['usdCost'] = self.usdCost
        data['exchange'] = self.exchange
        
        return data
        
        
    
