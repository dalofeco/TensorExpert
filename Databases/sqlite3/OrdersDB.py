import sqlite3
import time

class OrdersDB:
    """A class managing a DB of Orders 

    Attributes:
        dBCursor: sqlite3 database object 
        
    Functions: 
    """
    
    def __init__(self):

        self.dBConn = sqlite3.connect('databases/OrdersDB.db')
        self.dBCursor = self.dBConn.cursor()

    
    # Adds order object {price, amount} onto database
    def addOrder(self, order, buy, profit):
    # (buy is boolean value stating whether it was a buy order or not)

        actionType = "Sell";
        
        if (buy):
            actionType = "Buy";

        currentTime = time.time();

        query = "INSERT INTO Orders (BTCPrice, BTCAmount, ActionType, Timestamp) VALUES (" + str(order['price']) + ",";
        query += str(order['amount']) + ",\"" + actionType + "\"," + str(currentTime) + ");";

        self.dBCursor.execute(query);
        self.dBConn.commit();

        self.addProfit(profit, currentTime);

    # Add profit entry to database (profit is number)
    def addProfit(self, profit, currentTime):

        query = "SELECT OrderID FROM Orders WHERE Timestamp = " + str(currentTime) + ";";
        self.dBCursor.execute(query);
        rows = self.dBCursor.fetchall();

        query = "INSERT INTO Profits (Profit, OrderID, Timestamp) VALUES (" + str(profit) + "," + str(rows[0][0]) + "," + str(currentTime) + ");";

        self.dBCursor.execute(query);
        self.dBConn.commit();

    def printAll(self):

        query = "SELECT * FROM Orders";
        self.dBCursor.execute(query);
        rows = self.dBCursor.fetchall();

        for r in rows:
            print str(r) + " on " + str(time.ctime(r[2]));

        query = "SELECT * FROM Profits";
        self.dBCursor.execute(query);
        rows = self.dBCursor.fetchall();

        for r in rows:
            print str(r) + " on " + str(time.ctime(r[2]));
            

        
