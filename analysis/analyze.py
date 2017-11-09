import sqlite3;
import time

conn = sqlite3.connect("../databases/OrdersDB.db")
cursor = conn.cursor()

cursor.execute("SELECT BTCPrice, BTCAmount, (BTCAmount * BTCPrice), ActionType, Timestamp FROM Orders")
rows = cursor.fetchall()

for r in rows:
     print str(time.ctime(r[4])) + ": $" + str(r[2]) + " - " + str(r[1]) + " BTC at " + str(r[0]) + " USD - " + r[3];
