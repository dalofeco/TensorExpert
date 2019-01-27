'''
DatasetManager.py by Dalofeco

The DatasetManager class manages datasets.

January 2019
'''

from Authenticator.Authenticator import Authenticator
from Databases.CryptoMongoHelper import CryptoMongoHelper
from Analytics.CryptoAnalytics import CryptoAnalytics
from utils import Safe
import time


class DatasetManager:

    # Constructor to create an instance of an dataset manager
    def __init__(self):
        # Create an authenticator
        self.authenticator = Authenticator()

        # Initialize empty datasets dict storing datasets by id
        self.datasets = {}

        # Generate 1 dataset
        self.generateDataset("GDAX", "BTC-USD", (time.time() - 3600, time.time()))

    # Gets the datasets available by name
    #
    # RETURNS:
    #   datasets: <dict> - contains datasets by name
    #
    def getDatasets(self):
        return self.datasets

    # Gets the dataset summaries by name
    #
    # PARAMETERS:
    #   exchange: <string>
    #   currencyPair: <string>
    #   timeInterval: (startTimeID, endTimeID) - interval for dataset
    #
    # RETURNS:
    #   success: <boolean> - success value
    #
    def generateDataset(self, exchange, currencyPair, timeInterval):
        # Assume success
        success = True

        # Create a crypto analytics instance to fetch data
        cryptoAnalytics = CryptoAnalytics(exchange)
        prices = cryptoAnalytics.getIntervalPrices(currencyPair, timeInterval)

        dataset = {
            'name': 'The Dataset #1',
            'description': 'Best dataset!',
            'author': 'Dalofeco',
            'date': 'Jan 2019',
            'size': '2 GB',
            'vars': ['time', 'price', 'exchange'],
            'id': 'dataset01',
            'data': prices
        }

        self.datasets["dataset01"] = dataset

        return success

    # Gets the dataset summaries by name
    #
    # RETURNS:
    #   datasets: <dict> - contains datasets by name
    #

    def getDatasetSummaries(self):
        return self.datasets
