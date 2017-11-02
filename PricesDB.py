import sqlite3
import time

class PricesDB:
    """A class managing a DB of prices 

    Attributes:
        dBCursor: sqlite3 database object 
        
    Functions: 
    """
    
    def __init__(self):

        self.dBConn = sqlite3.connect('CryptoPrices.db')
        self.dBCursor = self.dBConn.cursor()

    
    # Adds price onto database
    def addPrice(self, price):
        
        query = "INSERT INTO BTC (Price, Timestamp) VALUES (" + str(price) + "," + str(time.time()) + ");";
        self.dBCursor.execute(query);
        self.dBConn.commit();

    def printAll(self):

        query = "SELECT * FROM BTC";
        self.dBCursor.execute(query);
        rows = self.dBCursor.fetchall();

        for r in rows:
            print str(r[1]) + " on " + str(time.ctime(r[2]));
            

    def marginAverage(self):

        timeThreshold = 5 * 60;
        self.dBCursor.execute("SELECT price FROM BTC WHERE Timestamp > " + str(time.time()-timeThreshold) + ";");
        rows = self.dBCursor.fetchall();

        marginAverage = 0;
        numOfPrices = len(rows);

        if (numOfPrices > 0):

            marginSum = 0;
            average = self.average();

            for r in rows:
                marginSum += average - r[0];

            marginAverage = marginSum / numOfPrices;

        return marginAverage;

        
    # Define average function
    def average(self):
        
        timeThreshold = 10 * 60;
        self.dBCursor.execute("SELECT price FROM BTC WHERE Timestamp > " + str(time.time()-timeThreshold) + ";");
        rows = self.dBCursor.fetchall();

        average = 0;
        numOfPrices = len(rows);

        if (numOfPrices > 0):

            priceSum = 0;
            
            for r in rows:
                priceSum += r[0];

            average = priceSum / numOfPrices;

        return average;


        
        
