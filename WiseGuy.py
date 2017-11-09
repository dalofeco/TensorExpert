class WiseGuy:

	def __init__(self):
	    
	    # Threshold to add onto prices when comparing to order price
	    self._priceThreshold = 2;
		# Threshold to add onto marginAverage decisions to avoid many buy/sell on close to zero
		self._marginAverageThreshold = 0.10;
		# Threshold to add onto average decisions to buy as check as possible
		self._averageThreshold = 2;

		# Define 2% percent of price drop before considering sale for loss mitigation  
		self._lossMitigationPercent = 0.02;

	    # Minimum percentage return of 0.2% before considering sale
		self._minPercentProfit = 0.002

        # Margin average and average lookback time in seconds
        self._marginLookbackSeconds = 2 * 60;
        self._averageLookbackSeconds = 2 * 60;
        self._marginLookbackLongSeconds = 10 * 60;

        # Create pricesDB class
        self.pricesDB = PricesDB.PricesDB();

        # Create ordersDB class
        self.ordersDB = OrdersDB.OrdersDB();


	# Function returns true if should sell according to parameters
	def shouldSell(self, orderPrice, latestPrice):

		# Calculate average and margin averages for the past defined number of seconds 
		average = self.pricesDB.average(self._averageLookbackSeconds);
		marginAverage = self.pricesDB.marginAverage(self._marginLookbackSeconds);
		marginAverageLong = self.pricesDB.marginAverageLong(self._marginLookbackLongSeconds);

		# CASE A: Losing Profit
		# If the order price is lower than latestPrice (with threshold for wiggle room)
		if (orderPrice < latestPrice - self._priceThreshold):
			do tht;

			# 1) SAFE MODE (prevent high losses)
			# If average is lower than 99.8% of original buy price
			if (average < (orderPrice * (1.0 - self._lossMitigationPercent))):
	        	# And price margin average still negative (price going down)
				if (marginAverage < 0 - self._marginAverageThreshold):
					# Then sell and mark as sold
					return True;

		# CASE B: Gaining Profit
		# If the order price is higher than the latest price (with threshold)
		elif (orderPrice > latestPrice + self._priceThreshold):

			# 2) DEVAULATION PREVENTION
			# If the average is currently lower than place order 
			if (orderPrice > average):
				# And the margin average is negative
				if (marginAverage < 0 - self._marginAverageThreshold):
					# And the long term margin is negative
					if (marginAverageLong < 0 - self._marginAverageThreshold):
						# Then sell and mark as sold
						return True;


	        # 3) PROFIT MODE 
			# If the latest price is higher than minimum profit margin
			if (latestPrice > (orderPrice * (1.0 + self.minPercentProfit))):
				# If margin average is negative (price won't keep going up) 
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


