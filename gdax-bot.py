import gdax
import time
import PricesDB
import Trader

# Create GDAX public client for price pulling
publicClient = gdax.PublicClient();

# Create GDAX authenitcalted client for price pulling, buying and selling orders, with 
#auth_client = gdax.AuthenticatedClient(key, b64secret, passphrase, product_id="BTC-USD")

# Create trader object for communicating with API
trader = Trader.Trader();

priceQuantity = 5 * 60 / 5; # 5 minutes = 60 seconds, every 5 seconds

# Create pricesDB class
pricesDB = PricesDB.PricesDB();

marginAverage = 0;

orderPlaced = False; 
start = True; 
      
# Saves key variables onto file
def saveProgress():
    
    # Open the file as traderFile
    with open ('trader-progress.txt', 'a') as traderFile:
        
        # Define the data to be stored
        data = "Time Stamp: " + str(time.asctime(time.localtime())) + "\nProfit: " + str(trader.profit) + "\nLatest Order: " + str(trader.order) + "\nOrder Placed: " + str(trader.orderPlaced) + "\nMarginal Avg: " + str(pricesList.marginAverage()) + "\nArray Full: " + str(pricesList.arrayFull) + "\nPriceAvg: " + str(pricesList.average()) + "\nLatestPrice: " + str(trader.latestPrice) + '\n\n-------------------------------------------------------------------------\n\n';
               
        # Write data and close file
        traderFile.write(data);
        traderFile.close();
        

def methodTwo():

    buyPrice = trader.getPrice();
    avg = pricesDB.marginAverage(buyPrice);
    while (avg < 0):
         buyPrice = trader.getPrice()
         avg = pricesDB.marginAverage(buyPrice)    
    trader.buy();

    # Loop infinitely
    while (start):

        sellMode = False;
        safeMode = False;

        # Wait 5 secodns
        time.sleep(5);

        # Catch all exceptions for printing
        try:

            # Get price
            price = trader.getPrice();

            # Add value to price list array
            pricesDB.addPrice(price);

             # Calculate the average market value from prices db for past x time (10 min)
            average = pricesDB.average(); 

            if (average > buyPrice * 1.005):
                sellMode = True;

            if (average < buyPrice * 0.995):
                safeMode = True;

            if (sellMode and pricesDB.marginAverage(price) < 0):
                trader.sell();
                methodTwo();

            elif (safeMode and pricesDB.marginAverage(price) > 0):
                trader.sell();
                methodTwo();

            print "Order Price: $" + str(buyPrice) + "USD - " + str(500/buyPrice) + " BTC";        
            print "[AVG, MarginAVG]: [" + str(average) + ", " + str(pricesDB.marginAverage(price)) + "]";
            print "Latest Price: " + str(price);
            print "Profit: " + str(trader.profit);

        except Exception as excep:
            print excep;


def methodOne():

    # Main Function
    while(start):
        
        print ("Sleeping 5 seconds...");
        
        # Wait five seconds
        time.sleep(5);
        
        # Try-catch clause for any errors in requests or process
        try:
        
            # Retrieve last market price value
            price = trader.getPrice(); 
            
            # Add last price value to prices array 
            pricesList.addPrice(price); 
            
            # Calculate the average market value from prices array
            marginAverage = pricesList.marginAverage(price); 
            
            print "New average: " + str(marginAverage);
            print "New price: " + str(price);
            print "Profit: " + str(trader.profit);
                
            # Only buy/sell when 10 minutes of data available
            if (pricesList.arrayFull):
                
                # When market value is negative
                if (marginAverage < -0.05):
                    
                    # Order has been placed
                    if (trader.orderPlaced):
                        
                       # Sell order at current value
                        trader.sell(); 
        
                # Otherwise, when market value is positive
                elif (marginAverage > 0.05):
                    
                    # If an order hasn't been placed
                    if (not trader.orderPlaced):
                        # Place an order at current value
                        trader.buy();
                        
            # Log transaction data 
            saveProgress();
            
        except Exception as excep:
            print excep;


methodTwo();
            
            

