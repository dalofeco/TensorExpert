'''
MediaAgentMongoHelper.py by Dalofeco

The MediaAgentMongoHelper class provides base functionality data access stored
within the MongoDB instance. 

'''

import datetime

from Databases.MongoHelper import MongoHelper
from Databases.MediaSources import MediaSources
from utils.Logger import Logger
from utils import Safe

# Database helper class for handling the MediaAgent via using the MediaSources
# database and information, providing convenient update and read functions
class MediaAgentMongoHelper(MongoHelper):
    
    # Define expected keys for each entry as a class variable
    _EXPECTED_ENTRY_KEYS =  ['title', 'author', 'summary', 'published', 'tags', 'url', '_id']    
    
    # Constructor for creating an instance of MediaAgentMongoHelper
    # Initializes a connection to the MongoDB server 
    #
    # PAREMETERS:
    #   sourceName: <string> defines source name for data
    #   url: <string> url of source 
    #
    def __init__(self, sourceName):
        
        # Define a LOGGER
        self.LOGGER = Logger(sourceName + "-MediaAgentMongoHelper")
        
        # Check exchange is supported
        if sourceName not in MediaSources.keys():
            
            # Log error and raise exception
            self.LOGGER.log("Media source not supported", True);
            raise Exception("Media source not supported:" + str(sourceName))
                    
        # Connect to database, no collection
        self.connectDatabase("MEDIA", sourceName);
        
    
    # Adds a new media entry object to the active database
    #
    # PARAMETERS:
    #   entry: <object> with values for new media entry to db
    #
    # RETURNS:
    #   success: <boolean>
    #
    def addEntry(self, entry):
        
        # Initialize success to false
        success = False
        
        # Make sure all expected values are supplied in entry
        if not (Safe.keysInDict(entry, self._EXPECTED_ENTRY_KEYS)):
            
            # Log and raise exception w/error msg
            errMsg = "New entry does not have all expected values."
            self.LOGGER.log(errMsg, True)
            raise Exception(errMsg)
            
        
        # Get timeID from entry
        timeID = entry['_id']
            
        # Try to find a document for the same id
        document = self.collection.find_one(
            { "_id": timeID },
            {
                "count": 1,
                "sum": 1,
            }
        )
        
        if (document):
            
            # Log
            self.LOGGER.log("Entry already in database. Skipping...", False)
            return
        
        else:
            
            # Add to database collection
            self.collection.insert_one(entry)
            
            # Mark success
            success = True
            
            
        return success
    
    
    # Deletes an entry from the database
    #
    # PARAMETERS:
    #   time: time in UNIX seconds
    #
    def delEntry(self, timeID):
        
        # Initialize success to false
        success = False
        
   
    
        