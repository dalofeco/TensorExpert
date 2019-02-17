'''
DatasetManager.py by Dalofeco

The DatasetManager class manages datasets.

February 2019
'''
import time

from Authenticator.Authenticator import Authenticator
from Datasets.TimeSeriesDataset import TimeSeriesDataset
from Datasets.CryptoDataset import CryptoDataset
from Datasets.Dataset import Dataset
from Analytics.CryptoAnalytics import CryptoAnalytics
from utils.Logger import Logger
from utils import Safe
import shutil
import json
import os


class DatasetManager:

    # Define dataset directory
    DATASETS_DIR = "Datasets/Datasets/"

    # Constructor to create an instance of an dataset manager
    def __init__(self):

        # Create an authenticator
        self.authenticator = Authenticator()

        # Create a logger
        self.LOGGER = Logger("DatasetManager")

        # Initialize empty datasets dict storing datasets by id
        self.datasets = {}



    #
    # Loads all datasets from disk
    #
    def loadDatasets(self, force_reload=True):

        # Force reload option clears datasets
        if force_reload:
            self.datasets = {}

        # Iterate through folders in dataset dir
        for dataset_id in os.listdir(self.DATASETS_DIR):

            # Make sure not loaded already
            if dataset_id not in self.datasets:

                # Define dataset path
                dataset_dir = self.DATASETS_DIR + dataset_id

                # If dataset exists
                if os.path.isdir(dataset_dir):

                    # Attempt to load dataset
                    dataset = self.loadDataset(dataset_id)

                    # Load dataset into dict if it is valid
                    if dataset:
                        self.datasets[dataset_id] = dataset

                    # Wipe it because the path exists
                    else:
                        self._deleteDataset(dataset_id)

    #
    # Loads a single dataset from disk
    #
    @staticmethod
    def loadDataset(dataset_id):

        # Define dataset to none in case loading not possible
        dataset = None

        # Define dataset directory
        dataset_dir = DatasetManager.DATASETS_DIR + dataset_id + '/'

        # Catch json decoding errors
        try:

            # Define the path to info.json and open it
            details_file_path = dataset_dir + "info.json"
            with open(details_file_path) as details_file:

                # Parse json into dict and close file
                details = json.load(details_file)
                details_file.close()

                # type MUST be specified in details
                if 'type' in details:

                    # Get the dataset type
                    datasetType = details['type']
                    if datasetType == 'CryptoDataset':

                        # Make sure all expected values are present
                        if Safe.keysInDict(details, CryptoDataset.EXPECTED_DETAILS):

                            # Get required author param
                            author = details['author']

                            # Create dataset instance and save in manager dictionary
                            dataset = CryptoDataset(dataset_id, author, details)

                        else:
                            Logger.logStatic("Insufficient details specified for dataset {}!"
                                             .format(dataset_id), "DatasetManager")
                    else:
                        Logger.logStatic("Unrecognized dataset type: {}".format(datasetType), "DatasetManager")
                else:
                    Logger.logStatic("Type is not specified!", "DatasetManager")

        except json.decoder.JSONDecodeError:
            pass    # dataset is None already
        except FileNotFoundError:
            pass    # file not found, incomplete dataset folder

        return dataset

    # Inner function to save a dataset
    def _saveDataset(self, dataset):

        # Define details filepath from id
        details_file_path = self.DATASETS_DIR + dataset.dataset_id + '/info.json'

        # Open details file to write (create mode)
        with open(details_file_path, 'w+') as details_file:
            # Get dataset summary
            details = dataset.summary()

            # Write details file and close it
            details_file.write(json.dumps(details))
            details_file.close()

    #
    # Deletes a dataset for specific id
    #
    def _deleteDataset(self, dataset_id):
        if os.path.isdir(self.DATASETS_DIR + dataset_id):
            shutil.rmtree(self.DATASETS_DIR + dataset_id)
            return True

    #
    # Public dataset deletion
    #
    def deleteDataset(self, dataset_id):

        success = False
        if dataset_id in self.datasets:
            success = self._deleteDataset(dataset_id)

        return success

    #
    # Tries to generate dataset directories
    #
    def _generateDirectories(self, dataset_id, sets):

        # Define dataset path from id
        dataset_path = self.DATASETS_DIR + dataset_id + '/'

        try:
            # Create base dataset dir
            os.mkdir(dataset_path)

            # Create a dir for each dataset
            for setName in sets:
                # Make sure not 0 split
                if sets[setName] != 0:
                    os.mkdir(dataset_path + setName)

        except OSError as e:
            self.LOGGER.log("Could not create dataset directories!")
            raise e

    # Generate a dataset of specified type
    async def generateDataset(self, details):

        # Make sure all expected dataset details are provided
        if Safe.keysInDict(details, Dataset.EXPECTED_CREATE_DETAILS):

            # Get dataset id and author
            dataset_id = details['dataset_id']
            author = details['author']

            # Generate the directory for dataset
            dataset_dir = self.DATASETS_DIR + dataset_id + '/'

            # Make sure the folder does not exist
            if os.path.exists(dataset_dir):
                self.LOGGER.log("Dataset already exists!", dataset_id)
                return False

            self.LOGGER.log("Starting time-series dataset creation...")

            # Get sets from details
            sets = details['sets']

            # Set default set breakdown
            if not sets:
                sets = {
                    'training': 80,
                    'testing': 15,
                    'validation': 5,
                    'holdout': 0,
                }

            # Generate directories
            self._generateDirectories(dataset_id, sets)

            # Initialize dataset to none
            dataset = None
            dataset_type = details['type']

            # Assume no success generating
            success = False

            # Crypto dataset type
            if dataset_type == 'CryptoDataset':

                # Make sure expected keys are specified
                if Safe.keysInDict(details, CryptoDataset.EXPECTED_CREATE_DETAILS):

                    dataset = CryptoDataset(dataset_id, author, details)
                    success = await dataset.generateDataset(details['name'],
                                                            author,
                                                            details['variables'],
                                                            details['description'],
                                                            details['time_interval'],
                                                            details['time_range'],
                                                            details['lookahead'],
                                                            details['step_size'],
                                                            sets)

            # If dataset was generated, save it
            if dataset and success:
                self._saveDataset(dataset)
                self.LOGGER.log("Successfully saved dataset!")

            # If not, delete its directories
            else:
                self._deleteDataset(dataset_id)
                self.LOGGER.log("Not successful, deleting...")
                return False
        else:
            self.LOGGER.logError("Insufficient details to generate dataset!")
            return False

        return True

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
    async def getDatasetData(self, dataset_id):

        # Assume no data
        data = None

        # Make sure dataset id exists
        if dataset_id in self.datasets:

            # Get specific dataset
            dataset = self.datasets[dataset_id]
            details = dataset.dataset

            # If recognized type
            if details['type'] == "CryptoDataset":
                cryptoAnalytics = CryptoAnalytics(details['exchange'])
                data = await cryptoAnalytics.getIntervalPrices(details['currency_pair'], details['time_interval'])

            else:
                self.LOGGER.logError("Did not recognize dataset type!")
        else:
            self.LOGGER.logError("Dataset id was not found.")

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
    async def generateCryptoDataset(self,
                              dataset_id,
                              name,
                              author,
                              variables,
                              description,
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
        dataset = CryptoDataset(dataset_id, exchange, currency_pair)
        success = await dataset.generateDataset(name, author, variables, description, time_interval,
                                time_range, lookahead, step_size, sets)

        return success
