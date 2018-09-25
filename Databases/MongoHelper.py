'''
MongoHelper.py by Dalofeco

The MongoHelper file provides a base class declaration for MongoHelper Database classes.

March 2018
'''

import datetime
from pymongo import MongoClient

class MongoHelper():

    # Define the URL and PORT for the MongoDB server
    _MONGO_HOST = '192.168.0.100';
    _MONGO_PORT = 27017
    
    # Connects the mongo helper to the specified database and client
    def connectDatabase(self, dbName, collectionName=None):
        
        # Define the client connection to the server and get database conn instance 
        self.client = MongoClient(self._MONGO_HOST, self._MONGO_PORT)
        self.db = self.client[dbName]
        
        # Only load collection if it's name is specified (optional)
        if (collectionName):
            self.collection = self.db[collectionName]
    
    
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
        if (time):
            currentDate = datetime.datetime.fromtimestamp(time)
        
        # Or get current time if not specified
        else:
            currentDate = datetime.datetime.today()

        timeID = ""
        
        if (seconds):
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
        
        # Initialize datetime object from time if specified
        if (time):
            currentDate = datetime.datetime.fromtimestamp(time)
        
        # Or get current time if not specified
        else:
            currentDate = datetime.datetime.today()
        
        timeDict = {}
        
        # Get all components of date in integer form
        timeDict['year'] = int(currentDate.strftime("%y"))
        timeDict['month'] = int(currentDate.strftime("%m"))
        timeDict['day'] = int(currentDate.strftime("%d"))
        timeDict['hour'] = int(currentDate.strftime("%H"))
        timeDict['minute'] = int(currentDate.strftime("%M"))
        timeDict['second'] = int(currentDate.strftime("%S"))
        
        return timeDict