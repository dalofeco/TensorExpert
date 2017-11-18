import gdax
from pymongo import MongoClient

# Define the URL for the MongoDB server
MONGO_URL = 'mongodb://192.168.0.102:27017/';

''' This class extends the gdax.WebsocketClient class
	to provide overridden functions for websocket events '''
class GDAXAgent(gdax.WebsocketClient):

	# GDAX-Agent Constructor Class
	def __init__(self):
		# Call superclass constructor on self
		gdax.WebsocketClient.__init__(self);

		# Initialize mongoclient
		self.mongoClient = MongoClient(MONGO_URL);

		# Get the database and collection from mongo
		self.db = self.mongoClient.CryptoPricesDB;

		# Define mongo collection for future intialization parameter
		self.btcCollection = self.db.BTCCollection;

		# instantiate a WebsocketClient instance, with a Mongo collection as a parameter
		# self.wsClient = gdax.WebsocketClient(url="wss://ws-feed.gdax.com", 
		# 								products="BTC-USD",
		# 								mongo_collection=btcCollection,
		# 								should_print=False);
	
	# Override websocket client methods for events
	def on_open(self):
		# Superclass on_open()
		gdax.WebsocketClient.on_open(self);

		# Define initialization parameters
		self.url = "wss://ws-feed.gdax.com";
		self.products="BTC-USD";
		self.should_print=False;
		# MongoDB parameter defined on constructor

		# Custom variables
		self.messageCount = 0;

	# On new message from websocket feed
	def on_message(self, msg):
		# Superclass on_message()
		gdax.WebsocketClient.on_message(self, msg);

		# Count num of messages
		self.messageCount += 1;

		# Make sure message is proper and as expected
		if ('price' in msg and 'type' in msg):
			# Print out contents of message
			print"Message type:", msg["type"],"\t@ {:.3f}".format(float(msg["price"]));
			print"Message count: ", self.messageCount;
			print"";

	# On close of websocket feed
	def on_close(self):
		# Superclass on_open()
		gdax.WebsocketClient.on_close(self);
		print("Closing Websocket Connection");


	# Start the websocket client on a background thread
	def startStream(self):
		self.start()

# End of GDAXAgent class definition


agent = GDAXAgent();
agent.startStream();