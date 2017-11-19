import gdax
import time
from logistics.utils import Safe
from databases import PricesDB
from pymongo import MongoClient

# Define the URL for the MongoDB server
# MONGO_URL = 'mongodb://192.168.0.102:27017/';

# Define the currency to fetch
CURRENCY = 'BTC';

''' This class extends the gdax.WebsocketClient class
	to provide overridden functions for websocket events '''
class GDAXAgent(gdax.WebsocketClient):

	# GDAX-Agent Constructor Class
	def __init__(self):
		# Call superclass constructor on self
		gdax.WebsocketClient.__init__(self);

		# Initialize mongoclient
		# self.mongoClient = MongoClient(MONGO_URL);

		# Get the database and collection from mongo
		# self.db = self.mongoClient.CryptoPricesDB;

		# Define mongo collection for future intialization parameter
		# self.btcCollection = self.db.BTCCollection;

		# instantiate a WebsocketClient instance, with a Mongo collection as a parameter
		# self.wsClient = gdax.WebsocketClient(url="wss://ws-feed.gdax.com", 
		# 								products="BTC-USD",
		# 								mongo_collection=btcCollection,
		# 								should_print=False);

		# Initialize pricesDB class
		self.pricesDB = PricesDB.PricesDB(CURRENCY);

		# Initialize orderBookDB class
		# self.orderBookDB = OrderBookDB.OrderBookDB(CURRENCY);

		# True constructor parameter means debugging mode
		self.safe = Safe.Safe(True);

	##################################################
	## Override websocket client methods for events ##
	##################################################

	# On open of websocket stream
	def on_open(self):
		# Superclass on_open()
		# gdax.WebsocketClient.on_open(self);

		# Define initialization parameters
		self.url = "wss://ws-feed.gdax.com";
		self.products="BTC-USD";
		self.should_print=False;

		# Custom variables
		self.messageCount = 0;

	# On new message from websocket feed
	def on_message(self, msg):
		# Superclass on_message()
		# gdax.WebsocketClient.on_message(self, msg);

		# Count num of messages
		self.messageCount += 1;

		print "Message number: ", self.messageCount;

		# Make sure message is proper and as expected
		if (self.safe.keysInDict(msg, ['type', 'time'])):

			messageType = msg['type'];

			# DONE orders
			if (messageType == 'done'):
				self.handleDoneOrder(msg);

			# OPEN orders
			elif (messageType == 'open'):
				self.handleOpenOrder(msg);

			# RECIEVED orders
			elif (messageType == 'received'):
				self.handleReceivedOrder(msg);	

			# MATCH orders
			elif (messageType == 'match'):
				self.handleMatchOrder(msg);

		else:
			print "Message type unknown";
	#print msg;


	# On close of websocket feed
	def on_close(self):
		# Superclass on_open()
		# gdax.WebsocketClient.on_close(self);
		print("Closing Websocket Connection");



	#####################################################################
	## METHODS to handle incoming orderbook entries of different types ##
	#####################################################################
	
	# Handle OPEN order type
	def handleOpenOrder(self, msg):

		price = None;
		orderSize = None;
		side = None;

		# Make sure order_type, size, and side is present
		if (self.safe.keysInDict(msg, ['side', 'price'])):
	
			# Get the order size and side of order (buy/sell)
			side = msg['side'];

			# Get the order time
			time = msg['time'];

			# Get the price for the open order
			price = msg['price'];

			if ('size' in msg):
				orderSize = msg['size'];
			elif ('remaining_size' in msg):
				orderSize = msg['remaining_size'];
			else:
				print "No size found for OpenOrder";
				print msg;
				exit();

			print "Open Order";
			self.orderBookDB.addOpenOrder(price, orderSize, side, time)

		else:
			print "Expected arguments for OPEN order not found.";

	# Handle MATCH order type
	def handleMatchOrder(self, msg):

		if (self.safe.keysInDict(msg, ['side', 'size', 'price'])):

			# Get side (buy/sell)
			side = msg['side'];

			# Get size of order
			size = msg['size'];

			# Get price
			price = msg['price'];

			print "Match Order";

		else:
			print "Expected arguments for MATCH order not found.";
			exit();
	
	

	# Handle RECIEVED order type
	def handleReceivedOrder(self, msg):

		# Make sure required keys in dict
		if (self.safe.keysInDict(msg, ['side', 'order_type'])):

			# Get the required data from received order
			# price = msg['price'];
			side = msg['side'];
			orderType = msg['order_type'];

			# If size is defined, save to order size
			if ('size' in msg):
				orderSize = msg['size'];

			# Else, funds should be defined
			elif ('funds' in msg):
				funds = msg['funds'];

			# Else, ABORT!
			else:
				print "No size found for ReceivedOrder";
				print msg;
				exit();

			print "Received Order";

		else:
			print "Expected arguments for RECEIVED order not found.";
			exit();

	# Handle DONE order type 
	def handleDoneOrder(self, msg):

		side = None;
		orderSize = None;
		orderID = None;

		# Make sure required keys in msg dict
		if (self.safe.keysInDict(msg, ['side', 'order_id'])):

			# Save side (buy/sell)
			side = msg['side'];

			# Get order id
			orderID = msg['order_id'];		

			print "Done Order";
			# DO STUFF

		else:
			print "Expected arguments for DONE order not found.";


	# Start the websocket client on a background thread
	def startStream(self):
		self.start()

	# Stop the websocket client stream
	def stopStream(self):
		self.stop();

# End of GDAXAgent class definition


agent = GDAXAgent();
agent.startStream();
time.sleep(30);
agent.stopStream();