import gdax
from pymongo import MongoClient

MONGO_URL = 'mongodb://192.168.0.102:27017/';

class MyWebSocketClient(gdax.WebsocketClient):

	def __init__(self, collection):
		gdax.WebsocketClient.__init__(self);
		# Define mongo collection from constructor for future intialization parameter
		self.mongo_collection = collection;
	
	# Override websocket client methods for events
	def on_open(self):
		# Define initialization parameters
		self.url = "wss://ws-feed.gdax.com";
		self.products="BTC-USD";
		self.should_print=False;
		# MongoDB parameter defined on constructor

		# Custom variables
		self.messageCount = 0;

	# On new message from websocket feed
	def on_message(self, msg):
		# Count num of messages
		self.messageCount += 1;

		# Make sure message is proper and as expected
		if ('price' in msg and 'type' in msg):
			# Print out contents of message
			print("Message type:", msg["type"],"\t@ {:.3f}".format(float(msg["price"])));
			print("Message count: ", self.messageCount);

	# On close of websocket feed
	def on_close(self):
		print("Closing Websocket Connection");

# End of MyWebSocketClient class definition


class GDAXAgent:

	# GDAX-Agent Constructor Class
	def __init__(self):

		# Initialize mongoclient
		mongoClient = MongoClient(MONGO_URL);

		# Get the database and collection from mongo
		db = mongoClient.CryptoPricesDB;
		self.btcCollection = db.BTCCollection;

		# Create websocket client
		self.wsClient = MyWebSocketClient(self.btcCollection);


		# instantiate a WebsocketClient instance, with a Mongo collection as a parameter
		# self.wsClient = gdax.WebsocketClient(url="wss://ws-feed.gdax.com", 
		# 								products="BTC-USD",
		# 								mongo_collection=btcCollection,
		# 								should_print=False);

	def start(self):
		self.wsClient.start()


agent = GDAXAgent();
agent.start();