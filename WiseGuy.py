class WiseGuy:

	def __init__(self):
	    
		# Threshold to add onto marginAverage decisions to avoid many buy/sell on close to zero
		self.marginAverageThreshold = 0.10;

		# Threshold to add onto average decisions to buy as check as possible
		self.averageThreshold = 2;

		# Define 2% percent of price drop before considering sale for loss mitigation  
		self._lossMitigationPercent = 0.02;

	    # Minimum percentage return of 0.2% before considering sale
		self._minPercentProfit = 0.002


	# Function returns true if should sell according to parameters
	def shouldSell(self, average, marginAverage, marginAverageLong, orderPrice):

		# SAFE MODE (prevent high losses)
		# If average is lower than 99.8% of original buy price
		if (average < (orderPrice * (1.0 - self._lossMitigationPercent))):
        	# And price margin average still negative (price going down)
			if (marginAverage < 0 - self.marginAverageThreshold):
				# Then sell and mark as sold
				return True;

		# Sell if the average is currently lower for 
		if (orderPrice > average):
			# And the margin average is negative
			if (marginAverage < 0 - self.marginAverageThreshold and marginAverageLong < 0 - self.marginAverageThreshold):
				# Then sell and mark as sold
				return True;



        # If the average is higher than minimum profit
		if (average > (orderPrice * (1.0))): # 1.0 * self.minPercentProfit
			# If margin average is negative (price won't keep going up) (or price is going HIGH)
			if (marginAverage < 0 - self.marginAverageThreshold):
				# Then sell and mark as sold
				return True;

		return False;


	# Function returns true if should sell according to parameters
	def shouldBuy(self, average, marginAverage, marginAverageLong, latestPrice):
	# marignAverageLong is a 10 minute marginal average

		# If the marginal average (minus threshold) is negative (within threshold)
		if ((marginAverage < 0 - self.marginAverageThreshold) or (marginAverageLong > 0)):

			# If the average - threshold is greater than the latestPrice OR long term average is fairly positive
			if (average - self.averageThreshold > latestPrice or marginAverageLong > 0.5):
				return True

		return False;


