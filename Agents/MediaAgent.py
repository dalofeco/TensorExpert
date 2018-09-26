'''
MediaAgent.py by Dalofeco

Declares a MediaAgent base class for media infomration gathering
that uses asynchronous functionalty with connection to a MediaMongoHelper 
instance for communication with MongoDB database.

'''

from Databases.MediaMongoHelper import MediaMongoHelper
from Databases.MediaSources import MediaSources
from utils.Logger import Logger
import time, json

class MediaAgent():
    
    # Save id for latest entry
    _LATEST_ENTRY_ID = 0;
    
    # Constructor for MediaAgent
    def __init__(self, sourceName):
                
        # Make sure exchange and currency pair are acceptable
        if (sourceName not in MediaSources.keys()):
            raise Exception("Invalid media source supplied to MediaAgent")    
        
        # Mongo helper for all currency pairs
        self.mongoHelper = MediaMongoHelper(sourceName)
                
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
    
    
    # Boilerplate for adding entry
    def addEntry(self, entry):
        
        # Get time id for entry and add it to entry
        timeID = self.mongoHelper.getTimeID(entry['published'])
        entry['_id'] = timeID
        
        # Make sure it happened after
        if (self._LATEST_ENTRY_ID < int(timeID)):
            
            # Add new entry and check for failure
            if (not self.mongoHelper.addEntry(entry)):

                # Log error message
                self.LOGGER.log("Failed to add new entry", True)

            # If successful log success
            else:

                # Save latest entry's timeID
                self._LATEST_ENTRY = timeID

                # Log success
                self.LOGGER.log("New entry added to database.")

        
        
        
            
     