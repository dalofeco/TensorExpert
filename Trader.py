import gdax
import time
import PricesDB
import OrdersDB
import WiseGuy

class Trader: 
    """Trader class that allows to buy, sell, and request prices

    Attributes:
        publicClient: GDAX PublicClient object for requests
        authClient: GDAX Authenticated client object for requests & buy/sell
        orderPlaced: boolean holding value of whether current order was placed
        money: amount of USD money held
        order: most recently placed order
        profit: calculation of profit through trade
        orderSize: amount of bitcoin to trade on each in USD
        latestPrice: holds the latest price recieved from server
        
    Functions: 
        buy(): buy bitcoin
        sell(): sell bitcoin
        fetchPrice(): get latest price and return
    """
    
    # Parameters
    # startingCash: starting money in dollars
    def __init__(self, startingCash):

        # Create GDAX public client for price pulling
        self.publicClient = gdax.PublicClient();

        # Create GDAX authenitcalted client for price pulling, buying and selling orders, with 
        #self.authClient = gdax.AuthenticatedClient(key, b64secret, passphrase, product_id="BTC-USD")

        self.orderPlaced = False;
        self.startingMoney = startingCash;
        self.money = startingCash;
        self.order = None;
        self.profit = 0.00;
        self.latestPrice = 0.00;

        # Limit requests to every five minutes
        self.requestRate = 5;

        # Margin average and average lookback time in seconds
        self._marginLookbackSeconds = 2 * 60;
        self._averageLookbackSeconds = 2 * 60;

        # Create wise guy (advisor) to define when to buy or sell
        self.wiseGuy = WiseGuy.WiseGuy();


        # Create pricesDB class
        self.pricesDB = PricesDB.PricesDB();

        # Create ordersDB class
        self.ordersDB = OrdersDB.OrdersDB();

    def printStatus(self):

        if (self.orderPlaced):
            print "Currently holding:";
        else:
            print "Last order was:";

        if (self.order != None):
            print "Order Price: $" + str(self.order['price']) + "USD - " + str(self.order['amount']) + " BTC"; 
        else:
            print "Ain't buying none o' that.";

        print "Average (2,5,10) mins: (" + str(self.pricesDB.average(2*60)) + "," + str(self.pricesDB.average(5*60)) + "," + str(self.pricesDB.average(2*60)) + ")";
        print "Margin Average (2,5,10) mins: (" + str(self.pricesDB.marginAverage(self.latestPrice, 2*60)) + "," + str(self.pricesDB.marginAverage(self.latestPrice, 5*60)) + "," + str(self.pricesDB.marginAverage(self.latestPrice, 10*60)) + ")";
        print "Latest Price: " + str(self.latestPrice);
        print "Immediate Profit: %.2f" % round(self.calculateProfit(), 2);
        print "";

    def buyMode(self):

        buy = False;

        while (not buy):

            # Sleep
            time.sleep(self.requestRate);

            try:

                # Fettch price 
                latestPrice = self.fetchPrice();
                average = self.pricesDB.average(self._averageLookbackSeconds);
                marginAverage = self.pricesDB.marginAverage(latestPrice, self._marginLookbackSeconds);
                marginAverageLong = self.pricesDB.marginAverage(latestPrice, 10 * 60);

                # Check if should buy
                buy = self.wiseGuy.shouldBuy(average, marginAverage, marginAverageLong, latestPrice);

                # Print out status
                self.printStatus();

            except Exception as excep:
                print excep;


        # Buy once wise guy decides its a good idea
        self.buy();

        return;

    def sellMode(self):

        # Boolean holds loop until sold
        sold = False;

        # Loop until sold
        while (not sold):

            # Wait defined secodns
            time.sleep(self.requestRate);

            # Catch all exceptions for later printing
            try:
                # Get price, auto added to DB
                price = self.fetchPrice();

                 # Calculate the average market value from prices db for past x time (2 min)
                average = self.pricesDB.average(self._averageLookbackSeconds); 
                
                # Calculate the margin average for the past two minutes and ten
                marginAverage = self.pricesDB.marginAverage(price, self._marginLookbackSeconds);
                marginAverageLong = self.pricesDB.marginAverage(price, 10 * 60);

                sold = self.wiseGuy.shouldSell(average, marginAverage, marginAverageLong, self.order['price'])

                self.printStatus();

            except Exception as excep:
                print excep;

        # Sell once wise guy decides its a good idea
        self.sell();

        return;

    


    # Starts the Trader using Margin Average algorithm
    def startMA(self):

        while (True):
            self.buyMode();
            self.sellMode();

        return;
        
    
    # Place purchase order function
    def buy(self):
        # Buy 0.01 BTC @ 100 USD
        # auth_client.buy(price='100', #USD
        #            size='0.01', #BTC
        #            product_id='BTC-USD')
        
        if (not self.orderPlaced):
        
            buyPrice = self.fetchPrice();
            
            # Save order
            self.order = {'price': buyPrice, 'amount': self.money / buyPrice};
            
            # Subtract investment from money
            self.money = 0;
            
            # Mark order as placed
            self.orderPlaced = True;

            print "Bought $" + str(buyPrice) + " USD - " + str(self.order['amount']) + " BTC";

            self.ordersDB.addOrder(self.order, True, self.calculateProfit());
                   
                   
    # Sell placed order function
    def sell(self):
        # Sell 0.01 BTC @ 200 USD
        # auth_client.sell(price='200.00', #USD
        #             size='0.01', #BTC
        #             product_id='BTC-USD')
        
        if (self.orderPlaced):
            
            sellPrice = self.fetchPrice();
            
            # Get BTC order amount
            orderAmount = self.order['amount'];

            order = {'amount': self.order['amount'], 
                     'price': sellPrice };
            
            # Add money to USD wallet
            self.money = self.money + (sellPrice * orderAmount);
            
            # Mark order as not placed
            self.orderPlaced = False;

            print "Sold $" + str(sellPrice) + " USD - " + str(orderAmount / sellPrice) + " BTC";

            self.ordersDB.addOrder(order, False, self.calculateProfit());

    # Calculates estimated money growth (profit) so far
    def calculateProfit(self):

        if (self.orderPlaced):
            btcWorth = (self.latestPrice * self.order['amount']);
            self.profit = btcWorth - self.startingMoney;
        else:
	        self.profit = self.money - self.startingMoney;

        return self.profit;


    # Gets price from GDAX API, adds onto database, and returns it
    def fetchPrice(self):

        price = -1;

        # Get price from gdax, update leatest price, and add to DB
        try:
                
            # Get product ticker for BTC-USD
            ticker = self.publicClient.get_product_ticker(product_id='BTC-USD');
        
            # Validate request returned
            if (ticker):
                if (ticker['price']):
                    price = float(ticker['price']);
                    self.latestPrice = price;
                    self.pricesDB.addPrice(price);
                else:
                    print "Error fetching price (1)";
            else:
                print "Error fetching price (2)";


        # If exception, probably could not connect to GDAX
        except Exception as excep:
            print "Failed to fetch price;";
            print excep;

        return price;
    
