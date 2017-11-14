from logistics import Trader

marginAverage = 0;

start = True; 

# Initialize a Trader starting with $200.00 USD
trader = Trader.Trader(200.00, "BTC");

# Begin trading with min percent profit
trader.startMA();
      

