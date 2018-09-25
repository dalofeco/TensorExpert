'''
MediaAgent.py by Dalofeco

Declares a MediaAgent base class for media infomration gathering
that uses asynchronous functionalty with connection to a MediaAgentMongoHelper 
instance for communication with MongoDB database.

'''

from Databases.MediaAgentMongoHelper import MediaAgentMongoHelper
from Databases.MediaSources import MediaSources
from utils.Logger import Logger
import time, json

class MediaAgent():
    
    # Constructor for MediaAgent
    def __init__(self, sourceName):
                
        # Make sure exchange and currency pair are acceptable
        if (sourceName not in MediaSources.keys()):
            raise Exception("Invalid media source supplied to MediaAgent")    
        
        # Mongo helper for all currency pairs
        self.mongoHelper = MediaAgentMongoHelper(sourceName)
                
        # Initialize msgCounter
        self.msgCounter = 0
        
        # Call overridable constructor
        self.__constructor__()
        
    def __constructor__(self):
        # Override this method instead of overriding __init__ constructor 
        pass
    
    async def periodicRestart(self, hours):
        
        # Loop infinitely
        while True:
            
            # Sleep defined hours (in seconds), then stop
            time.sleep(60 * 60 * hours)
            self.stop()
            
            # Wait 5 seconds, and start agent
            time.sleep(5)
            self.start()
            
    
    def start(self):
        # Override this method 
        pass
        
    # Changes class variable to stop loop
    def stop(self):
        # Can override
        self.active = False
    
            
     