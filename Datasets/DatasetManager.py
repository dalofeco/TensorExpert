'''
DatasetManager.py by Dalofeco

The DatasetManager class manages datasets.

January 2019
'''

from Authenticator.Authenticator import Authenticator
from Databases.CryptoMongoHelper import CryptoMongoHelper
from utils import Safe




class DatasetManager:

    # Constructor to create an instance of an dataset manager
    def __init__(self):

        # Create an authenticator
        self.authenticator = Authenticator()

        # Initialize empty datasets dict storing datasets by name
        self.datasets = {
            'The Dataset #1': {
                'author': 'Dalofeco',
                'created': 'Jan 2019',
                'size': '2 GB',
            }
        }

    # Gets the datasets available by name
    #
    # RETURNS:
    #   datasets: <dict> - contains datasets by name
    #
    def getDatasets(self):

        return self.datasets

    # Gets the dataset summaries by name
    #
    # RETURNS:
    #   datasets: <dict> - contains datasets by name
    #
    def getDatasetSummaries(self):

        return self.datasets


