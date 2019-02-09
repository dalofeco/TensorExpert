'''
DatasetManager.py by Dalofeco

The DatasetManager class manages datasets.

February 2019
'''

from Authenticator.Authenticator import Authenticator
from Datasets.TimeSeriesDataset import TimeSeriesDataset
from Datasets.CryptoDataset import CryptoDataset
from Datasets.Dataset import Dataset
from Analytics.CryptoAnalytics import CryptoAnalytics
from utils.Logger import Logger
import shutil
import os


class DatasetManager:

    # Define expected details to generate new dataset
    EXPECTED_DETAILS = [
        "dataset_id", "name", "author", "description", "variables",  "sets",
        "time_interval", "time_range", "lookahead", "step_size",
        "exchange", "currency_pair"
    ]

    # Constructor to create an instance of an dataset manager
    def __init__(self):
        # Create an authenticator
        self.authenticator = Authenticator()

        # Create a logger
        self.LOGGER = Logger("DatasetManager")

        # Define dataset directory
        self.DATASETS_DIR = "Datasets/Datasets/"

        # Initialize empty datasets dict storing datasets by id
        self.datasets = {}

        # Load available datasets
        self.loadDatasets()

    #
    # Deletes a dataset for specific id
    #
    def deleteDataset(self, dataset_id):
        if os.path.isdir(self.DATASETS_DIR + dataset_id):
            shutil.rmtree(self.DATASETS_DIR + dataset_id)

    #
    # Loads datasets summaries from disk
    #
    def loadDatasets(self):

        # Iterate through folders in dataset dir
        for datasetName in os.listdir(self.DATASETS_DIR):
            if os.path.isdir(self.DATASETS_DIR + datasetName):
                # Load dataset into dict
                self.datasets[datasetName] = TimeSeriesDataset(datasetName)

    #
    # Gets the loaded datasets summaries by name
    #
    # RETURNS:
    #   datasets: <dict> - contains dataset details by id
    #
    def getDatasetSummaries(self):

        datasetSummaries = {}

        # Iterate through loaded datasets
        for datasetName in self.datasets:
            datasetSummaries[datasetName] = self.datasets[datasetName].summary()

        return datasetSummaries

    #
    # Gets the data for a specific dataset
    #
    # Parameters:
    #   dataset_id: <string> - id of dataset to get data for
    #
    # Returns:
    #   data: {}
    #
    def getDatasetData(self, dataset_id):

        data = None

        # Load dataset
        dataset = Dataset(dataset_id)
        if dataset.type == "CryptoDataset":
            dataset = CryptoDataset(dataset_id)
            print(dataset.summary())
            cryptoAnalytics = CryptoAnalytics(dataset.exchange)
            data = cryptoAnalytics.getIntervalPrices(dataset.currency_pair, dataset.time_interval)

        else:
            self.LOGGER.logError("Did not recognize dataset type!")

        return data


    #
    # Generates a crypto dataset
    #
    # PARAMETERS:
    #   exchange: <string>
    #   currencyPair: <string>
    #   timeInterval: (startTimeID, endTimeID) - interval for dataset
    #
    # RETURNS:
    #   success: <boolean> - success value
    #
    def generateCryptoDataset(self,
                              datasetID,
                              name,
                              author,
                              description,
                              variables,
                              time_interval,
                              time_range,
                              lookahead,
                              step_size,
                              exchange,
                              currency_pair,
                              sets=None):
        # Assume success
        success = True

        # Create new crypto dataset and generate it to populate and save it
        dataset = CryptoDataset(datasetID, exchange, currency_pair)
        dataset.generateDataset(name, author, variables, time_interval,
                                time_range, lookahead, step_size, sets, description)

        return success
