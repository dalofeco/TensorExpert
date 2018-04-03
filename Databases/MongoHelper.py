'''
MongoHelper.py by Dalofeco

The MongoHelper file provides a base class declaration for MongoHelper Database classes.

March 2018
'''

from pymongo import MongoClient

class MongoHelper():

    # Define the URL and PORT for the MongoDB server
    _MONGO_HOST = '192.168.0.102';
    _MONGO_PORT = 27017
    
    # Connects the mongo helper to the specified database and client
    def connectDatabase(self, dbName, collectionName=None):
        
        # Define the client connection to the server and get database conn instance 
        self.client = MongoClient(self._MONGO_HOST, self._MONGO_PORT)
        self.db = self.client[dbName]
        
        # Only load collection if it's name is specified (optional)
        if (collectionName):
            self.collection = self.db[collectionName]
        