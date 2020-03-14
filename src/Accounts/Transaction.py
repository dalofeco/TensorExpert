'''
Transaction.py by Dalofeco

The Transaction class models a single transaction made by a Trader. 

March 2018
'''

from Constants import Exchanges
from utils import Safe
import time, csv

class Transaction():
    
    # Define expected keys
    EXPECTED_KEYS = ["currency", "baseCurrency", "pairPrice",
                     "baseUSDPrice", "side", "amount", "fee", "exchange"]
    
    # Constructor (data must have all keys)
    def __init__(self, data):
        
        # Make sure all expected keys are present
        if (Safe.keysInDict(data, self.EXPECTED_KEYS)):    
            
            # If time is specified, get it, else set to now
            if ('time' in data.keys()):
                self.time = data['time']
            else:
                self.time = time.time()
                
            # Get currency data
            self.currency = data['currency']
            self.baseCurrency = data['baseCurrency']
            self.pairPrice = float(data['pairPrice'])
            self.baseUSDPrice = float(data['baseUSDPrice'])
            
            # Get more relevant data
            self.exchange = data['exchange']
            self.side = data['side']
            self.amount = float(data['amount'])
            self.fee = float(data['fee'])
            
            # Calculate other fields from recieved
            self.pairUSDPrice = self.pairPrice * self.baseUSDPrice;
            self.baseCost = self.amount * self.pairPrice;
            self.usdCost = self.amount * self.pairUSDPrice;
            
        else:
            raise Exception("Did not find expected keys for new transaction")
            sys.exit()
            
    # Export data in JSON friendly dict format
    def export(self):
        
        data = {}
        data['time'] = self.time
        data['currency'] = self.currency
        data['baseCurrency'] = self.baseCurrency
        data['pairPrice'] = self.pairPrice
        data['baseUSDPrice'] = self.baseUSDPrice
        data['pairUSDPrice'] = self.pairUSDPrice
        data['side'] = self.side
        data['amount'] = self.amount
        data['fee'] = self.fee
        data['baseCost'] = self.baseCost
        data['usdCost'] = self.usdCost
        data['exchange'] = self.exchange
        
        return data
        
        
    
