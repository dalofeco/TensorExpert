import sqlite3
import time

# Class for general safety precautions
from logistics.utils import Safe

class PricesDB:
    """A class managing a DB of prices 

    Attributes:
        _dBConn: sqlite3 database connection
        _dBCursor: sqlite3 database cursor
        _currency: type of currency
        _
        
    Functions: 
    """
    
    # Constructor function
    def __init__(self, currency):

        # Initialize safe class for safety & quality
        self.safe = Safe.Safe();

        # Define accepted currencies
        acceptedCurrencies = ["BTC", "ETH"];

        # Make sure currency defined is accepted
        if (self.safe.inputValidator(currency, acceptedCurrencies)):
            self._currency = currency;
        else:
            raise Exception("Illegal value for currency. Accepted values are: " + str(acceptedCurrencies));

        # Initialize database objects
        self._dBConn = sqlite3.connect('databases/OrderBookDB.db')
        self._dBCursor = self._dBConn.cursor()


    #####################
    ## PRIVATE METHODS ##
    #####################

    # Add a new buy order to orderbook database
    def _addBuyOrder(self, price, size, timestamp):

        # Prepare the sqlite3 query
        query = "INSERT INTO " + self._currency + "BuyOrders";;
        query += " (Timestamp, Price, Size) VALUES (";
        query += str(timestamp) + "," str(price) + "," + str(size) + ");"

        # Execute the sqlite3 query
        self._dBCursor.execute(query);
        self._dBConn.commit();

    # Add a new sell order to orderbook database
    def _addSellOrder(self, price, size, timestamp):

        # Prepare the sqlite3 query
        query = "INSERT INTO " + self._currency + "SellOrders";;
        query += " (Timestamp, Price, Size) VALUES (";
        query += str(timestamp) + "," str(price) + "," + str(size) + ");"

        # Execute the sqlite3 query
        self._dBCursor.execute(query);
        self._dBConn.commit();

    #########################
    ### Interface Methods ###
    #########################

    # Adds entry to database an open order
    def addOpenOrder(self, price, size, side, timeString):
        acceptedSideStrings = ['buy, sell'];

        # ---! NOTE TO SELF: ADD VALIDATION OF TIME STRING
        # Get and parse time
        timeStruct = time.strptime(timeString, "%Y-%m-%dT%H:%M:%S");
        timeSeconds = time.mktime(timeStruct);

        # Make sure side is valid
        if (self.safe.inputValidator(side, acceptedSideStrings)):
            if (side == 'buy'):
                self._addBuyOrder(price, size, time);
            elif (side == 'sell'):
                self._addSellOrder(price, size, time);
            else:
                print "## InputValidator is flawed."
                exit();

        else:
            print "Illegal value for side.";
            exit();

   

    # Adds price onto database
    def addPrice(self, price):
        
        query = "INSERT INTO " + self._currency + " (Price, Timestamp) VALUES (" + str(price) + "," + str(time.time()) + ");";
        self._dBCursor.execute(query);
        self._dBConn.commit();

    def printAll(self):

        query = "SELECT * FROM " + self._currency;
        self._dBCursor.execute(query);
        rows = self._dBCursor.fetchall();

        for r in rows:
            print str(r[1]) + " on " + str(time.ctime(r[2]));
            

    # Calculates the marginal average for the past number of seconds
    def marginAverage(self, price, timeThreshold):

        marginAverage = -1;

        # Between 0 and 30 minutes
        if (timeThreshold > 0 and timeThreshold < 60 * 30):

            # Execute database query and fetch values
            self._dBCursor.execute("SELECT price FROM " + self._currency + " WHERE Timestamp > " + str(time.time()-timeThreshold) + ";");
            rows = self._dBCursor.fetchall();

            marginAverage = 0;
            numOfPrices = len(rows);

            if (numOfPrices > 0):

                marginSum = 0;

                for r in rows:
                    marginSum += price - r[0];

                marginAverage = marginSum / numOfPrices;

        else:
            print "marginAverage: [minutes has to been (0<minutes<60)]";

        return marginAverage;

        
    # Define average function for the past number of seconds 
    def average(self, timeThreshold):
        
        average = -1;

        # Seconds between 0 and 30 minutes
        if (timeThreshold > 0 and timeThreshold < 60 * 30):

            # Execute database query and fetch values
            self._dBCursor.execute("SELECT price FROM " + self._currency + " WHERE Timestamp > " + str(time.time()-timeThreshold) + ";");
            rows = self._dBCursor.fetchall();

            average = 0;
            numOfPrices = len(rows);

            if (numOfPrices > 0):

                priceSum = 0;
                
                for r in rows:
                    priceSum += r[0];

                average = priceSum / numOfPrices;

        else:
            print "average: [minutes has to been (0<minutes<60)]";

        return average;


        
        
