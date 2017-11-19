import gdax
import time
from logistics.utils import Safe
from databases import PricesDB
from pymongo import MongoClient

# Define the URL for the MongoDB server
# MONGO_URL = 'mongodb://192.168.0.102:27017/';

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
		self.pricesDB = PricesDB.PricesDB('BTC');

		# True constructor parameter means verbose
		self.safe = Safe.Safe(True);

	
	# Override websocket client methods for events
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

		price = None;
		orderType = None;
		orderSize = None;
		messageType = None;

		# Count num of messages
		self.messageCount += 1;

		print "Message number: ", self.messageCount;


		# Make sure message is proper and as expected
		if (self.safe.keysInDict(msg, ['type', 'time'])):

			messageType = msg['type'];
			time = msg['time'];
			price = None;
			funds = None;

			if ('price' in msg):
				price = msg['price'];
			elif ('funds' in msg):
				funds = msg['funds'];
			else:
				print "No price or funds";
				exit();

			# DONE orders
			if (messageType == 'done'):

				if (self.safe.keysInDict(msg, ['side'])):

					# Save side (buy/sell)
					side = msg['side'];

					# Get order size
					if ('size' in msg):
						orderSize = msg['size'];
					elif ('remaining_size' in msg):
						orderSize = msg['remaining_size'];
					else:
						print "No size found for RemainingOrder";
						print msg;
						exit();					


					print "Done Order";
					# DO STUFF

				else:
					print "Expected arguments for DONE order not found.";

			# OPEN orders
			elif (messageType == 'open'):

				# Make sure order_type, size, and side is present
				if (self.safe.keysInDict(msg, ['side'])):
			
					# Get the order size and side of order (buy/sell)
					side = msg['side'];

					if ('size' in msg):
						orderSize = msg['size'];
					elif ('remaining_size' in msg):
						orderSize = msg['remaining_size'];
					else:
						print "No size found for OpenOrder";
						print msg;
						exit();

					print "Open Order";
					# DO STUFF

				else:
					print "Expected arguments for OPEN order not found.";

			# RECIEVED orders
			elif (messageType == 'received'):
				# 
				if (self.safe.keysInDict(msg, ['side'])):
					if ('reason' in msg):
						print "REASON";
						print msg;
						exit();

					side = msg['side'];

					if ('order_type' in msg):
						orderType = msg['order_type'];
						if ('size' in msg):
							orderSize = msg['size'];
						elif ('remaining_size' in msg):
							orderSize = msg['remaining_size'];
						else:
							print "No size found for RecievedOrder";
							print msg;
							exit();
					else:
						print "No order type in MatchOrder";
						print msg;

					

					

					print "Received Order";

				else:
					print "Expected arguments for RECEIVED order not found.";

			# MATCH orders
			elif (messageType == 'match'):

				if (self.safe.keysInDict(msg, ['side', 'size'])):

					side = msg['side'];
					size = msg['size'];
					if ('order_type' in msg):
						orderType = msg['orderType'];
					else:
						print "Match order without order_type";
						print msg;

					print "Match Order";

				else:
					print "Expected arguments for MATCH order not found.";
			
			else:
				print "Message type unknown";
			#print msg;


	# On close of websocket feed
	def on_close(self):
		# Superclass on_open()
		# gdax.WebsocketClient.on_close(self);
		print("Closing Websocket Connection");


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