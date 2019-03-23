'''
MediaMongoHelper.py by Dalofeco

The MediaMongoHelper class provides base functionality data access stored
within the MongoDB instance. 

'''

import datetime

from Databases.MongoHelper import MongoHelper
from Constants.MediaSources import MediaSources
from utils.Logger import Logger
from utils import Safe


# Database helper class for handling the MediaAgent via using the MediaSources
# database and information, providing convenient update and read functions
class MediaMongoHelper(MongoHelper):

    # Define error message codes
    _ENTRY_EXISTS_ERROR = -1
    
    # Define expected keys for each entry as a class variable
    _EXPECTED_ENTRY_KEYS =  ['title', 'author', 'summary', 'published', 'tags', 'url', '_id', 'source']    
    
    # Constructor for creating an instance of MediaMongoHelper
    # Initializes a connection to the MongoDB server 
    #
    # PAREMETERS:
    #   sourceName: <string> defines source name for data
    #   url: <string> url of source 
    #
    def __init__(self, sourceName=None):

        super().__init__()
        
        # Define a LOGGER
        self.LOGGER = Logger("MediaMongoHelper")
        
        # Save the source name for logging
        self.sourceName = sourceName
        
        # Check if source name supplied
        if sourceName:

            # Check exchange is supported
            if sourceName not in MediaSources['RSS'].keys():

                # Log error and raise exception
                self.LOGGER.log("Media source not supported")
                raise Exception("Media source not supported:" + str(sourceName))

            # Connect to database, source name collection
            self.connectDatabase("MEDIA", sourceName)
            
        else:
            # Otherwise connect to media database, no collection 
            self.connectDatabase("MEDIA")

    # Adds a new media entry object to the active database
    #
    # PARAMETERS:
    #   entry: <object> with values for new media entry to db
    #
    # RETURNS:
    #   success: <boolean> 
    #
    async def addEntry(self, entry):
        
        # Initialize success to false
        success = False

        try:
        
            # Make sure all expected values are supplied in entry
            if not (Safe.keysInDict(entry, self._EXPECTED_ENTRY_KEYS)):

                # Raise exception w/error msg
                errMsg = "New entry does not contain all expected values."
                raise Exception(errMsg)

            # All expected values present
            else:
                # Get timeID from entry object
                timeID = entry['_id']

                # Try to find a document for the same id
                document = await (self.collection.find_one(
                    { "_id": timeID },
                    {
                        "count": 1,
                        "sum": 1,
                    }
                ))

                # If a document was returned, entry exists
                if document:

                    # Log
                    self.LOGGER.log("{} entry already in database. Skipping...".format(self.sourceName))

                # Document does not exist
                else:

                    # Add to database collection
                    await self.collection.insert_one(entry)
                    self.LOGGER.log("New entry added to {} database".format(self.sourceName))

                    # Mark success
                    success = True

        except Exception as ex:
            self.LOGGER.logException(ex, "Could not add entry")

        return success

    #
    # Deletes an entry from the database
    #
    # PARAMETERS:
    #   time: time in UNIX seconds
    #
    async def delEntry(self, timeID):
        
        # Initialize success to false
        success = False
        return success
        
    # Gets media entries for a specified time interval and source
    #
    # PARAMETERS:
    #   source: <string> - source name
    #   interval: <[float, float]> - tuple of unix time interval
    
    async def getIntervalEntries(self, source, interval):
        
        # Define empty media entries list
        entries = []
        
        # Make sure source is acceptable and known
        if not (source in MediaSources['RSS'].keys()):
            
            # Log error
            self.LOGGER.logError("Invalid media source supplied!")
            raise Exception("Invalid media source supplied.")
        
        else:
            
            # Make sure source is present in database
            if source in self.db.collection_names():
                
                # Get interval start and end times
                startTime = interval[0]
                endTime = interval[1]

                # Define the start and end IDs
                startTimeID = self.getTimeID(startTime, seconds=True)
                endTimeID = self.getTimeID(endTime, seconds=True)
            
                # Load database collection for media source
                collection = self.db[source]
                
                # Find and iterate the hour entries in defined time range
                async for mediaDocument in collection.find(
                    {
                        "_id": 
                        {
                            '$gt': startTimeID, 
                            '$lt': endTimeID
                        }, 
                    }
                ):
                
                    # Append entry
                    entries.append(mediaDocument)

            # Not present, log error
            else:
                self.LOGGER.logError(str(source) + " - Source acceptable but not present in database.")
        
        return entries
