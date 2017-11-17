import sqlite3
import time

class PricesDB:
    """A class managing a DB of prices 

    Attributes:
        dBCursor: sqlite3 database object 
        
    Functions: 
    """
    
    def __init__(self, currency):

        self.dBConn = sqlite3.connect('databases/CryptoPrices.db')
        self.dBCursor = self.dBConn.cursor()

        self._currency = currency;

    
    # Adds price onto database
    def addPrice(self, price):
        
        query = "INSERT INTO " + self._currency + " (Price, Timestamp) VALUES (" + str(price) + "," + str(time.time()) + ");";
        self.dBCursor.execute(query);
        self.dBConn.commit();

    def printAll(self):

        query = "SELECT * FROM " + self._currency;
        self.dBCursor.execute(query);
        rows = self.dBCursor.fetchall();

        for r in rows:
            print str(r[1]) + " on " + str(time.ctime(r[2]));
            

    # Calculates the marginal average for the past number of seconds
    def marginAverage(self, price, timeThreshold):

        marginAverage = -1;

        # Between 0 and 30 minutes
        if (timeThreshold > 0 and timeThreshold < 60 * 30):

            # Execute database query and fetch values
            self.dBCursor.execute("SELECT price FROM " + self._currency + " WHERE Timestamp > " + str(time.time()-timeThreshold) + ";");
            rows = self.dBCursor.fetchall();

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
            self.dBCursor.execute("SELECT price FROM " + self._currency + " WHERE Timestamp > " + str(time.time()-timeThreshold) + ";");
            rows = self.dBCursor.fetchall();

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


        
        
