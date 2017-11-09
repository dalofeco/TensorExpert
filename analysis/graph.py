import sqlite3;
import matplotlib
matplotlib.use('QT4Agg');

import matplotlib.pyplot as plt
import time

# Define max and min prices for y axis
maxPrice = 7900;
minPrice = 7200;

conn = sqlite3.connect("../databases/OrdersDB.db")
cursor = conn.cursor()

cursor.execute("SELECT BTCPrice, BTCAmount, (BTCAmount * BTCPrice), ActionType, Timestamp FROM Orders WHERE ActionType = 'Buy'")
buyRows = cursor.fetchall()

sellPrices = [];
sellTimestamps = [];

cursor.execute("SELECT BTCPrice, TimeStamp, ActionType FROM Orders WHERE ActionType = 'Sell'")
sellRows = cursor.fetchall()

buyPrices = [];
buyTimestamps = [];

prices = []
timestamps = []

conn2 = sqlite3.connect("../databases/CryptoPrices.db")
cursorPrices = conn2.cursor()

cursorPrices.execute("SELECT Price, Timestamp FROM BTC")
rows = cursorPrices.fetchall()

for r in rows:
     prices.append(r[0])
     timestamps.append(r[1])

for r in buyRows:
     print str(time.ctime(r[4])) + ": $" + str(r[2]) + " - " + str(r[1]) + " BTC at " + str(r[0]) + " USD - " + r[3];
     buyPrices.append(r[0])
     buyTimestamps.append(r[4])

for r in sellRows:
     sellPrices.append(r[0])
     sellTimestamps.append(r[1])

plt.plot(timestamps, prices, c="black");
plt.scatter(buyTimestamps, buyPrices);
plt.scatter(sellTimestamps, sellPrices, c="red");
plt.ylabel("BTC Order Price")
plt.xlabel("Timestamps");
plt.axis([time.time()-(12*60*60),time.time(),minPrice,maxPrice])
plt.show();
