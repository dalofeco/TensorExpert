import gdax

class Trader: 
    """Trader class that allows to buy, sell, and request prices

    Attributes:
        publicClient: GDAX PublicClient object for requests
        orderPlaced: boolean holding value of whether current order was placed
        order: most recently placed order
        profit: calculation of profit through trade
        orderSize: amount of bitcoin to trade on each in USD
        latestPrice: holds the latest price recieved from server
        
    Functions: 
        buy(): buy bitcoin
        sell(): sell bitcoin
        getPrice(): get latest price and return
    """
    
    def __init__(self):
        self.publicClient = gdax.PublicClient();
        self.orderPlaced = False;
        self.orderSize = 500.00;
        self.order = None;
        self.profit = 0.00;
        self.latestPrice = 0.00;
    
    
    # Place purchase order function
    def buy(self):
        # Buy 0.01 BTC @ 100 USD
        # auth_client.buy(price='100', #USD
        #            size='0.01', #BTC
        #            product_id='BTC-USD')
        
        if (not self.orderPlaced):
        
            buyPrice = self.getPrice();
            
            # Save order
            self.order = {'price': buyPrice, 'amount': self.orderSize / buyPrice};
            
            # Subtract investment from profit
            self.profit = self.profit - self.orderSize;
            
            # Mark order as placed
            self.orderPlaced = True;

            print "Bought $" + str(buyPrice) + " USD - " + str(self.orderSize / buyPrice) + " BTC";
                   
                   
    # Sell placed order function
    def sell(self):
        # Sell 0.01 BTC @ 200 USD
        # auth_client.sell(price='200.00', #USD
        #             size='0.01', #BTC
        #             product_id='BTC-USD')
        
        if (self.orderPlaced):
            
            sellPrice = self.getPrice();
            
            # Get BTC order amount
            orderAmount = self.order['amount'];
            
            # Subtract investment from profit
            self.profit = self.profit + (sellPrice * orderAmount);
            
            # Mark order as not placed
            self.orderPlaced = False;

            print "Sold $" + str(sellPrice) + " USD - " + str(self.orderAmount / sellPrice) + " BTC";


    
    # Request latest price from GDAX API 
    def getPrice(self):
        
        # Default return value to -1
        price = -1;
        
        # Get product ticker for BTC-USD
        ticker = self.publicClient.get_product_ticker(product_id='BTC-USD');
        
        # Validate request returned
        if (ticker):
            if (ticker['price']):
                
                
                price = float(ticker['price']);
                self.latestPrice = price;
                
        return price;