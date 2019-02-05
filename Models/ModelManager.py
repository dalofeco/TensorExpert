'''
ModelManager.py by Dalofeco

The ModelManager class manages models.

February 2019
'''

from Authenticator.Authenticator import Authenticator
from Analytics.CryptoAnalytics import CryptoAnalytics
from utils import Safe
import time


class ModelManager:

    # Constructor to create an instance of an model manager
    def __init__(self):
        # Create an authenticator
        self.authenticator = Authenticator()

        # Initialize empty models dict storing models by id
        self.models = {}

        # Generate 1 model
        self.generateModel("GDAX", "BTC-USD", (time.time() - 3600, time.time()))

    # Gets the models available by name
    #
    # RETURNS:
    #   models: <dict> - contains models by name
    #
    def getModels(self):
        return self.models

    # Gets the model summaries by name
    #
    # PARAMETERS:
    #   exchange: <string>
    #   currencyPair: <string>
    #   timeInterval: (startTimeID, endTimeID) - interval for model
    #
    # RETURNS:
    #   success: <boolean> - success value
    #
    def generateModel(self, exchange, currencyPair, timeInterval):
        # Assume success
        success = True

        # Create a crypto analytics instance to fetch data
        cryptoAnalytics = CryptoAnalytics(exchange)
        prices = cryptoAnalytics.getIntervalPrices(currencyPair, timeInterval)

        model = {
            'name': 'The Model #1',
            'description': 'Best model!',
            'author': 'Dalofeco',
            'date': 'Jan 2019',
            'size': '2 GB',
            'vars': ['time', 'price', 'exchange'],
            'id': 'model01',
            'data': prices
        }

        self.models["model01"] = model

        return success

    # Gets the model summaries by name
    #
    # RETURNS:
    #   models: <dict> - contains models by name
    #

    def getModelSummaries(self):
        return self.models
