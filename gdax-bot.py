import Trader

marginAverage = 0;

start = True; 

# Initialize a Trader starting with $200.00 USD, selling for 0.5% profit, cutting losses at 5% loss
trader = Trader.Trader(200.00);

# Begin trading with min percent profit
trader.startMA();
      

