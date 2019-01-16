'''
Trader.py by Dalofeco

The Trader class models a trader and their transactions, capable 
of automatingtrading by listening to the specified subclass of
WiseGuy for insight on data, and conducting trades.

March 2018
'''

import time, datetime
import json, math
from Analytics.WiseGuy import WiseGuy
from Databases.MongoHelper import MongoHelper
from Constants.Exchanges import Exchanges

# Import for colorful print output
from utils import Color
color = Color.Color;

# Define request rate (in seconds)
REFRESH_RATE = 2;

# Define transaction fee (for simulation)
TRANSACTION_FEE = 0.00;

# Simulation mode ON or OFF
SIMULATION_MODE = True;

class Trader: 
    """Trader class that allows to buy, sell, and request prices

    Attributes:
        currencyPairs: array of currency pair strings
        orderPlaced: boolean holding value of whether current order was placed
        money: amount of USD money held
                
        mongoHelper: a class to help manage the orders database
        wiseGuy: a WiseGuy class, with the decision making rules for buy/sell decisions
        refresh: seconds to wait between data refresh
        
    Functions: 
        buyMode(): fetch price waiting to buy (by asking WiseGuy)
        sellMode(): fetch price waiting to sell (by asking WiseGuy)
        startMA(): cycles endlessly between buyMode() and sellMode()
        fetchPrice(): get latest price and return
        printStatus(): prints current status of Trader
        buy(): buy bitcoin
        sell(): sell bitcoin
        calculateProfit(): calculates current immediate profit
    """
    
    # Parameters
    def __init__(self, loadFile=None):
        
        # Create wallet specifying optional load file
        self.wallet = Wallet(loadFile)
        
        
        
#        # Define currency pairs and exchanges array
#        self.currencyPairs = []
#        self.exchanges = []
#        
#        # Check every exchange supplied
#        for exchange in exchanges:
#            
#            # Make sure exchange is acceptable
#            if (exchange not in Exchanges.keys()):
#                raise Exception("Invalid exchange supplied to Trader")
#                sys.exit()
#            else:
#                self.exchanges.append(exchange)
#            
#        # Make sure currency pairs are acceptable
#        for currencyPair in currencyPairs:
#            if (currencyPair in Exchanges[exchange]['currencyPairs']):
#                self.currencyPairs.append(currencyPair)
#                
#            else:
#                raise Exception("Invalid currency pair supplied to Trader")
#                sys.exit()
#                

        # Initialize auth gdax client to none
        self.authClient = None;

        # Initialize authenticated gdax client if not in simulation mode
        if (not SIMULATION_MODE):

            # Load credentials file
            with open ("credentials/sandbox-credentials.json") as credentialsFile:
                credentials = json.load(credentialsFile);
                key = credentials['key'];
                b64secret = credentials['secret'];
                passphrase = credentials['passphrase'];

                # Create GDAX authenitcalted client for price pulling, buying and selling orders, with 
                self.authClient = gdax.AuthenticatedClient(key, 
                                                        b64secret, 
                                                        passphrase,
                                                        api_url="https://api-public.sandbox.gdax.com");

        self.startingMoney = startingCash;
        self.money = startingCash;

        # Limit requests to every num of defined minutes
        self.refreshRate = REFRESH_RATE;

        # Create ordersDB class
        self.mongoHelper = MongoHelper(exchange, currencyPairs)

        # Create wise guy (advisor) to define when to buy or sell
        self.wiseGuy = WiseGuy.WiseGuy(currency);

        
    # Starts the trading routine
    async def startTrading(self):
        
        # Infinite loop while active
        while(self.active):
            
            # Analyze market 
            analysis = self.wiseGuy.analyze(self.currencyPairs)
            
            time.sleep(self.refreshRate)
            
            
        
        
        
    # Starts the Trader using Margin Average algorithm
    def startMA(self):

        while (True):
            self.buyMode();
            self.sellMode();

        return

    def buyMode(self):

        buy = False;

        while (not buy):

            # Sleep
            time.sleep(REQUEST_RATE);

            try:

                # Fetch price 
                self.fetchPrice();

                orderBook = self.fetchOrderBook();

                # Check if should buy
                buy = self.wiseGuy.shouldBuy(self.latestPrice);

                # Print out status
                self.printStatus();

            except Exception as excep:
                print excep;


        # Buy once wise guy decides its a good idea
        self.buy(self.latestPrice);

        return;

    def sellMode(self):

        # Boolean holds loop until sold
        sold = False;

        # Loop until sold
        while (not sold):

            # Wait defined secodns
            time.sleep(REQUEST_RATE);

            # Catch all exceptions for later printing
            try:
                # Get price, auto added to DB
                self.fetchPrice();

                sold = self.wiseGuy.shouldSell(self.order['price'], self.latestPrice);

                self.printStatus();

            except Exception as excep:
                print excep;

        # Sell once wise guy decides its a good idea
        self.sell(self.latestPrice);

        return;
        
    
    # Place purchase order function
    # Returns true if successful, false if not
    def buy(self, buyPrice):

        # Make sure order not yet placed
        if (not self.orderPlaced):

            # Subtract margin from price to avoid taker's fees
            buyPrice = buyPrice * (1 - self._priceMarginPercentage)

            # Calculate max coins bought with transaction fee
            # coinsAmount = (self.money * (1 - TRANSACTION_FEE)) / buyPrice;
            
            # Calculate max coins w/out transaction fee
            coinsAmount = self.money / buyPrice;
            
            # Round down to five decimal precision
            coinsAmount *= 100000;
            coinsAmount = math.floor(coinsAmount);
            coinsAmount /= 100000;

            # Calculate actual investment amount (w/rounded down coins amount) 
            investmentAmount = (coinsAmount * buyPrice);

            # Save order
            self.order = {'price': buyPrice, 'amount': coinsAmount, 'type': 'buy'};

            # Make sure not in simulation mode, and authenticated client initialized properly
            if (not SIMULATION_MODE and self.authClient != None):
                
                # Place buy order using authenticated API
                buyResponse = self.authClient.buy(price=buyPrice, 
                                                size=coinsAmount, 
                                                product_id=self.CURRENCY + "-USD",
                                                type="limit",
                                                time_in_force="GTT",
                                                cancel_after="1");
                print "Immediate response: ";
                print buyResponse;

                # Make sure response object is present
                if (buyResponse != None):

                    # If message in response, print message (buying order failed)
                    if ('message' in buyResponse):
                        print buyResponse['message'];
                        return False;

                    # If message not in response, then got proper response w/expected params
                    else:
                        if ('settled' in buyResponse):
                            orderSettled = buyResponse['settled'];
                            orderId = buyResponse['id'];
                            orderStatus = buyResponse['status'];
                            print "Placing order:";
                            print buyResponse;

                            # While the order is not settled, fetch order info
                            while (not orderSettled):
                                time.sleep(REQUEST_RATE);
                                buyResponse = self.authClient.get_order(orderId);
                                orderSettled = buyResponse['settled'];
                                print "Order not settled, getting order info: ";
                                print buyResponse;
                        else:
                            print buyResponse;
                            return False;

            else:
                # State its being simulated (in bold)
                print color.BOLD + "Simulation Mode (BUY)" + color.END;
            
            # Subtract investment amount from money
            self.money -= investmentAmount;

            # Mark order as placed
            self.orderPlaced = True;

            print "Bought $" + str(buyPrice) + " USD - " + str(coinsAmount) + " " + self._currency;

            self.ordersDB.addOrder(self.order, True, self.calculateProfit());

            return True;

        # If order is already placed..
        else:
            print "Trying to buy with order in place...";
            return False;
                   
    # Place sell order function
    # Returns true if successful, false if not
    def sell(self, sellPrice):
        
        # Check that the order has already been place
        if (self.orderPlaced):

            # Add price threshold for avoidance of taker fees
            sellPrice = sellPrice * (1 + self._priceMarginPercentage);
            
            # Get BTC order amount
            orderAmount = self.order['amount'];

            # Make sure not in simulation mode and client authenticated
            if (not SIMULATION_MODE and self.authClient != None):

                # Place sell order via authenticated client
                sellResponse = self.authClient.sell(price=sellPrice, 
                                                    size=orderAmount,
                                                    product_id=(self.CURRENCY + "-USD"),
                                                    type="limit",
                                                    time_in_force="GTT",
                                                    cancel_after="1");

                print "Immediate sell response: ";
                print sellResponse;

                if (sellResponse != None):

                    # If message in response, print message (selling order failed)
                    if ('message' in sellResponse):
                        print sellResponse['message'];
                        return False;

                    else:
                        orderId = sellResponse['id'];
                        orderSettled = sellResponse['settled'];
                        print "Placing order:";
                        print sellResponse;

                        while (not orderSettled):
                            time.sleep(REQUEST_RATE);
                            print "Sell order not settled, getting order info: ";
                            sellResponse = self.authClient.get_order(orderId);

                            if ('settled' in sellResponse):
                                orderSettled = sellResponse['settled'];
                                print sellResponse;
                            else:
                                print sellResponse;
                                return False;
            else:
                print "Simulation Mode (SELL)";

            order = {'amount': orderAmount, 
                     'price': sellPrice,
                     'type': 'sell' };
            
            # Calculate sell order profit without % transaction fee
            soldProfit = (orderAmount * sellPrice) # * (1 - TRANSACTION_FEE);

            # Add full amount of money to local USD wallet
            self.money += soldProfit;
            
            # Mark order as not placed
            self.orderPlaced = False;

            print "Sold $" + str(sellPrice) + " USD - " + str(orderAmount) + " " + self._currency;

            self.ordersDB.addOrder(order, False, self.calculateProfit());

            return True;


    # Calculates estimated money growth (profit) so far
    def calculateProfit(self):

        if (self.orderPlaced):
            orderWorth = (self.latestPrice * self.order['amount']);
            self.profit = (self.money + orderWorth) - self.startingMoney;
        else:
	        self.profit = self.money - self.startingMoney;

        return self.profit;


    # Gets price from GDAX API, adds onto database, and returns it
    def fetchPrice(self):

        price = -1;

        # Get price from gdax, update leatest price, and add to DB
        try:
                
            # Get product ticker for BTC-USD
            ticker = self.publicClient.get_product_ticker(product_id=self._currency + "-USD");
        
            # Validate request returned
            if (ticker):
                if ('price' in ticker):
                    price = float(ticker['price']);
                    self.latestPrice = price;
                    self.wiseGuy.addPriceToDB(price);
                else:
                    print "Error fetching price (1)";
                    print ticker;
            else:
                print "Error fetching price (2)";
                print ticker;


        # If exception, probably could not connect to GDAX
        except Exception as excep:
            print "Failed to fetch price;";
            print excep;

        return price;
        

    # Fetches level 2 order book from GDAX 
    def fetchOrderBook(self):

        orderBook = None;

        # Try to get level 2 orderbook from gdax
        try:

            # Get order book
            orderBook = self.publicClient.get_product_order_book(self._currency + "-USD", level=2);

            # If expected keys not in there, error
            if (not 'asks' in orderBook or not 'bids' in orderBook):
                print("Error getting order book.");
                print orderBook;
                exit();

        # Exception management
        except Exception as excep:
            print excep;

        return orderBook;



    def printStatus(self):

        if (self.orderPlaced):
            print "Currently holding:";

        if (self.order != None):
            if (not self.orderPlaced):
                print "Last order was:";
            print "Order Price: $" + str(self.order['price']) + "USD - " + str(self.order['amount']) + " " + self._currency; 

        else:
            print "Ain't buying none o' that.";

        print "Latest Price: " + str(self.latestPrice);
        print "Immediate Profit: %.2f" % round(self.calculateProfit(), 2);
        print color.BOLD + str(datetime.datetime.now()) + color.END;
        print "";



    
