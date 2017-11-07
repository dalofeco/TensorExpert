import gdax
import time
import PricesDB
import OrdersDB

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
    
    # Constructor takes in starting $$$ (float) and minProfitPercentage ()
    def __init__(self, startingCash):
        self.publicClient = gdax.PublicClient();
        self.orderPlaced = False;
        self.startingMoney = startingCash;
        self.money = startingCash;
        self.order = None;
        self.profit = 0.00;
        self.latestPrice = 0.00;

        # Create GDAX authenitcalted client for price pulling, buying and selling orders, with 
        #self.authClient = gdax.AuthenticatedClient(key, b64secret, passphrase, product_id="BTC-USD")

        # Create pricesDB class
        self.pricesDB = PricesDB.PricesDB();

        # Create ordersDB class
        self.ordersDB = OrdersDB.OrdersDB();

    def printStatus(self):
        if (self.orderPlaced):
            print "Order Price: $" + str(self.order['price']) + "USD - " + str(self.order['amount']) + " BTC";        
        print "[AVG, MarginAVG]: [" + str(self.pricesDB.average()) + ", " + str(self.pricesDB.marginAverage(self.latestPrice    )) + "]";
        print "Latest Price: " + str(self.latestPrice);
        print "Profit: %.2f" % round(self.calculateProfit(), 2);
        print "";

    def buyMode(self):

        # Fetch latest price and calculate margin average
        marginAvg = self.pricesDB.marginAverage(self.fetchPrice());

        # While the marginal average is negative, keep refreshing prices
        while (marginAvg < 0):
            self.printStatus();
            # Sleep five seconds
            time.sleep(5);
            marginAvg = self.pricesDB.marginAverage(self.fetchPrice());

        # Buy once marginal average is positive
        self.buy();

        return;

    def sellMode(self):
        sold = False;

        # Loop until sold
        while (not sold):

            # Wait 5 secodns
            time.sleep(5);

            # Catch all exceptions for later printing
            try:
                # Get price, auto added to DB
                price = self.fetchPrice();

                 # Calculate the average market value from prices db for past x time (2 min)
                average = self.pricesDB.average(); 

                # SAFE MODE (prevent high losses)
                # If average is lower than 99.8% of original buy price
                if (average < self.order['price'] * 0.998):
                    # And price margin average still negative (price going down)
                    if (self.pricesDB.marginAverage(price) < 0):
                        # Then sell and mark as sold
                        self.sell();
                        sold = True;

                # If the average is higher than minimum profit
                if (average > (self.order['price'] * (1 + self.minPercentProfit))):
                    # If margin average is negative (price won't keep going up)
                    if (self.pricesDB.marginAverage(price) < 0):
                        # Then sell and mark as sold
                        self.sell();
                        sold = True;

                self.printStatus();

            except Exception as excep:
                print excep;

        return;

    


    # Starts the Trader using Margin Average algorithm
    def startMA(self, minPercentProfit):
        if (1 > minPercentProfit and 0 < minPercentProfit):
            self.minPercentProfit = minPercentProfit;

            while (True):
                self.buyMode();
                self.sellMode();

        else:
            print "Invalid value for minPercentProfit: value should be between 0 and 1";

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
            
            # Add money to USD wallet
            self.money = self.money + (sellPrice * orderAmount);
            
            # Mark order as not placed
            self.orderPlaced = False;

            print "Sold $" + str(sellPrice) + " USD - " + str(orderAmount / sellPrice) + " BTC";

            self.ordersDB.addOrder(self.order, False, self.calculateProfit());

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
    
