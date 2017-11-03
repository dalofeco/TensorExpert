import Trader

marginAverage = 0;

start = True; 

# Initialize a Trader starting with $500.00 USD
trader = Trader.Trader(500.00);

# Begin trading with 0.005 min percent profit
trader.startMA(0.005);
      

