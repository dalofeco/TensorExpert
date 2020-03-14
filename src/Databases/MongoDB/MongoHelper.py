'''
MongoHelper.py by Dalofeco

The MongoHelper file provides a base class declaration for MongoHelper Database classes.

'''

import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from Databases.DatabaseHelper import DatabaseHelper
from utils import Safe


class MongoHelper(DatabaseHelper):

    # Define the URL and PORT for the MongoDB server
    _MONGO_HOST = '192.168.0.100'
    _MONGO_PORT = 27017

    # Constructor
    def __init__(self):

        # Define class variables
        self.client = None
        self.db = None
        self.collection = None
    
    # Connects the mongo helper to the specified database and client
    def connect(self, db_name, collection_name=None):
        
        # Define the client connection to the server and get database conn instance 
        self.client = AsyncIOMotorClient(self._MONGO_HOST, self._MONGO_PORT)
        self.db = self.client[db_name]
        
        # Only load collection if it's name is specified (optional)
        if collection_name:
            self.collection = self.db[collection_name]

    # Expected value definitions
    _EXPECTED_TIME_DICT_VALUES = ["year", "month", "day", "hour", "minutes", "seconds"]

    # Generates the document ID based on the current timestamp
    #
    # PARAMETERS:
    #   time: <float> (optional) - timestamp representing UNIX time in seconds
    # RETURNS:
    #   timeID: <string> 
    #   time: <[<int>, <int>, <int>]> (hours, mins, seconds)
    #   seconds: <boolean> - if true, output id with mins and seconds
    #
    def getTimeID(self, time=None, seconds=False):

        # Initialize to None
        currentTime = None

        # Initialize datetime object from time if specified
        if time:
            currentDate = datetime.datetime.utcfromtimestamp(time)

        # Or get current time if not specified
        else:
            currentDate = datetime.datetime.utcnow()

        timeID = ""

        if seconds:
            timeID = currentDate.strftime("%y%m%d%H%M%S")
        else:
            timeID = currentDate.strftime("%y%m%d%H")

        return timeID

    # Returns time values as integers in dictionary form
    #
    # PARAMETERS:
    #   time: <float> (optional) - timestamp representing UNIX time in seconds
    #
    def getTimeDict(self, time=None):

        # Initialize to None
        currentTime = None

        # Initialize datetime object (UTC) from time if specified
        if time:
            currentDate = datetime.datetime.utcfromtimestamp(time)

        # Or get current time in UTC if not specified
        else:
            currentDate = datetime.datetime.utcnow()

        # Define a dict
        timeDict = dict()

        # Get all components of date in integer form
        timeDict['year'] = int(currentDate.strftime("%y"))
        timeDict['month'] = int(currentDate.strftime("%m"))
        timeDict['day'] = int(currentDate.strftime("%d"))
        timeDict['hour'] = int(currentDate.strftime("%H"))
        timeDict['minute'] = int(currentDate.strftime("%M"))
        timeDict['second'] = int(currentDate.strftime("%S"))

        return timeDict

    # Returns the time dictionary for a timeID
    #
    # PARAMETERS:
    #   timeID: <string> - timeID to convert to a dictionary
    #   seconds: <boolean> - specify if seconds included in timeID
    #
    def getTimeDictFromID(self, timeID, seconds=False):

        # Get length of timeID
        idLen = len(timeID)

        # Check if ID is of right length
        if idLen != 8 and idLen != 12:
            # Define error message, log and raise exception
            errorMsg = "Invalid length for timeID supplied to getTimeDictFromID()"
            self.LOGGER.log(errorMsg)
            raise Exception(errorMsg)

        # Define empty timeDict
        timeDict = dict()

        # Get year month day and hour from ID
        timeDict['year'] = 2000 + int(timeID[0:2])
        timeDict['month'] = int(timeID[2:4])
        timeDict['day'] = int(timeID[4:6])
        timeDict['hour'] = int(timeID[6:8])

        # If seconds specify, account for seconds
        if seconds:

            # Make sure proper id length
            if idLen == 12:
                # Set minutes and seconds
                timeDict['minute'] = int(timeID[8:10])
                timeDict['second'] = int(timeID[10:12])

            else:
                # Define error message, log and raise exception
                errorMsg = "Cannot return dict with seconds with ID length not 12 (improper format): getTimeDictFromID()"
                self.LOGGER.log(errorMsg)
                raise Exception(errorMsg)

        # Not accounting for seconds in timeID 
        else:
            # Set minute and second to 0
            timeDict['minute'] = 0
            timeDict['second'] = 0

        return timeDict

    # Gets the timestamp from the timeDict
    #
    # PARAMETERS
    #   timeDict: <dict> - contains entries for year, month, hour ...
    #
    def getTimestampFromDict(self, timeDict):

        # Initialize to 0
        timestamp = 0

        # Make sure expected keys available in timeDict
        if Safe.keysInDict(timeDict, _EXPECTED_TIME_DICT_VALUES):

            # Get the date for the timeDict
            date = datetime.datetime(
                timeDict['year'],
                timeDict['month'],
                timeDict['day'],
                timeDict['hour'],
                timeDict['minute'],
                timeDict['second'],
                tzinfo=datetime.timezone.utc,
            );

            # Get the timestamp
            timestamp = date.timestamp()

        return timestamp