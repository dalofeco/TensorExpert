'''
WiseGuy.py by Dalofeco

The WiseGuy class models an interface to subclass and provide key insights
to Traders. 

March 2018
'''

from utils import Safe
from Agents.Agent import ACCEPTABLE_CURRENCY_PAIRS
from Agents.Agent import ACCEPTABLE_EXCHANGES

### Customizable parameters ###
# Marginal average lookback times in minutes
MARGIN_LOOKBACK_MINS = 2;
MARGIN_MID_LOOKBACK_MINS = 5;
MARGIN_LONG_LOOKBACK_MINS = 10;

# Average lookback time in minutes
AVG_LOOKBACK_MINS = 4;
AVG_SHORT_LOOKBACK_MINS = 0.5;


class WiseGuy:

	def __init__(self, currency="BTC"):

		# Define type of currency that is to be traded
		self._currency = currency;
	
		# Threshold % to add onto prices when comparing to order price
		self._priceThreshold = 0.0005;
		# Threshold to add onto marginAverage decisions to avoid many buy/sell on close to zero
		self._marginAverageThreshold = 0.10;
		# Threshold to add onto average decisions to buy as check as possible
		self._averageThreshold = 2;

		# Define 0.1% percent of price drop before considering sale for loss mitigation  
		self._lossMitigationPercent = 0.005;
		# Minimum percentage return of 0.25% before considering sale 
		self._minPercentProfit = 0.0025

		# Margin average and average lookback time in seconds
		self._marginLookbackSeconds = MARGIN_LOOKBACK_MINS * 60;
		self._marginLookbackMidSeconds = MARGIN_MID_LOOKBACK_MINS * 60;
		self._marginLookbackLongSeconds = MARGIN_LONG_LOOKBACK_MINS * 60;
		self._shortAverageLookbackSeconds = AVG_SHORT_LOOKBACK_MINS * 60;
		self._averageLookbackSeconds = AVG_LOOKBACK_MINS * 60;

		# Holds the latest market price
		self.latestPrice = 0;

		# Create pricesDB class
		self.pricesDB = PricesDB.PricesDB(currency);
        
    
    # Analyzes currency pairs and return analysis results
    def analyze(self, currencyPairs, exchange):
        
        if (not Safe.keysInDict(currencyPairs, ACCEPTABLE_CURRENCY_PAIRS)):
            raise Exception("Invalid currency pair provided to WiseGuy")
            sys.exit()
        if (not exchange in ACCEPTABLE_EXCHANGES):
            raise Exception("Invalid exchange provided to WiseGuy")
            sys.exit()
            
        
    

	# Function returns true if should sell according to parameters
	def shouldSell(self, orderPrice, latestPrice):

		# Calculate average and margin averages for different lenghts of time
		average = self.pricesDB.average(self._averageLookbackSeconds);
		shortAverage = self.pricesDB.average(self._shortAverageLookbackSeconds);
		marginAverage = self.pricesDB.marginAverage(latestPrice, self._marginLookbackSeconds);
		marginAverageMid = self.pricesDB.marginAverage(latestPrice, self._marginLookbackMidSeconds);
		marginAverageLong = self.pricesDB.marginAverage(latestPrice,self._marginLookbackLongSeconds);

		print "Average (1,4,10) mins: (" + str(self.pricesDB.average(1*60)) + "," + str(average) + "," + str(self.pricesDB.average(10*60)) + ")";
		print "Margin Average (2,5,10) mins: (" + str(marginAverage) + "," + str(marginAverageMid) + "," + str(marginAverageLong) + ")";

		# CASE A: Losing Profit
		# If the order price is greater than short term average (with threshold for wiggle room)
		if (orderPrice > (shortAverage * (1 - self._priceThreshold))):

			# 1) SAFE MODE (prevent high losses)
			# If average is lower than defined mitigation percent of original order price
			if (average < (orderPrice * (1.0 - self._lossMitigationPercent))):
	        	# And price margin average still negative (price going down)
				if (marginAverage < (0 - self._marginAverageThreshold)):
					# Then sell 
					return True;

		# CASE B: Gaining Profit
		# If the order price is lower than the short term average (with threshold)
		elif (orderPrice < (shortAverage * (1 + self._priceThreshold))):

			# 2) DEVAULATION PREVENTION
			# If the order price is above average
			if (orderPrice > average):
				# And the margin average is negative enough
				if (marginAverage < (0 - self._marginAverageThreshold)):
					# And the mid term margin is negative enough
					if (marginAverageMid < (0 - self._marginAverageThreshold)):
						# Then sell 
						return True;


	        # 3) PROFIT MODE 
			# If the short term average price is higher than minimum profit margin
			if (latestPrice > (shortAverage * (1.0 + self._minPercentProfit))):
				# If margin average is negative (price won't keep going up) 
				if (marginAverage < (0 - self._marginAverageThreshold)):
					# Then sell 
					return True;

		return False;


	# Function returns true if should sell according to parameters
	def shouldBuy(self, latestPrice):

		# Calculate average and margin averages for different lenghts of time
		average = self.pricesDB.average(self._averageLookbackSeconds);
		marginAverage = self.pricesDB.marginAverage(latestPrice, self._marginLookbackSeconds);
		marginAverageMid = self.pricesDB.marginAverage(latestPrice, self._marginLookbackMidSeconds);
		marginAverageLong = self.pricesDB.marginAverage(latestPrice, self._marginLookbackLongSeconds);

		print "Average (1,4,10) mins: (" + str(self.pricesDB.average(1*60)) + "," + str(average) + "," + str(self.pricesDB.average(10*60)) + ")";
		print "Margin Average (2,5,10) mins: (" + str(marginAverage) + "," + str(marginAverageMid) + "," + str(marginAverageLong) + ")";

		# If the short term marginal average is positive (within twice threshold)
		if (marginAverage > 0 + (2 * self._marginAverageThreshold)) :
			# If the mid term marginal avg is negative
			if (marginAverageMid < 0 - self._marginAverageThreshold):
				# If the long term marginal avg is negative
				if (marginAverageLong < 0 - self._marginAverageThreshold):
					# If the latest price is below average
					if (latestPrice < (average + self._averageThreshold)):
						# Then, buy.
						return True

			if (marginAverage > 5 and marginAverageMid > 6 and marginAverageLong > 6):
				print "Bought cause it's going uuuuup";
				return True;



		return False;

	def addPriceToDB(self, price):
		self.pricesDB.addPrice(price);

