'''
Dataset.py by Dalofeco

The DatasetHelper class connects to the MongoDB and reshapes 
the data to be usable in the training process.

February 2019
'''

import os
import numpy as np
import tensorflow as tf
from utils.Logger import Logger
from utils import Safe
import json

import abc


#
# Dataset class for building dataset and providing
#   tf.data.Dataset datasets for use in training and testing
#
class Dataset:
    # Define acceptable keys for dataset sets
    TRAINING_KEYS = ['train', 'training']
    VALIDATION_KEYS = ['validation', 'dev']
    TEST_KEYS = ['test']
    HOLDOUT_KEYS = ['holdout']

    # Define expected details for datasets (extend these if adding variables)
    EXPECTED_DETAILS = [
        "name", "author", "description", "date", "size",
        "variables", "sets", "input_length", "total_samples", "type",
    ]

    # Constructor function defines database helper for
    # supplied exchange 
    #
    #   Parameters:
    #       id: <string> - dataset id to use (in Datasets folder)
    #
    def __init__(self, datasetID):

        # Define a logger
        self.LOGGER = Logger("Dataset")

        # Save dataset id
        self.datasetID = datasetID

        # Define datasets base path
        self.DATASET_DIR = "Datasets/Datasets/" + self.datasetID + "/"
        self.DETAILS_FILE = self.DATASET_DIR + "info.json"

        # Load details if dataset exists
        if os.path.exists(self.DATASET_DIR) and self.loadDetails():
            pass

        # Details not loaded, initialize to default empty values
        else:
            self.name = None
            self.author = None
            self.description = None
            self.date = None
            self.size = None
            self.variables = None
            self.sets = None
            self.input_length = None
            self.total_samples = None
            self.type = None

    #
    # Gets the summary of dataset details
    #
    def summary(self):
        return {
            'id': self.datasetID,
            'name': self.name,
            'author': self.author,
            'description': self.description,
            'date': self.date,
            'size': self.size,
            'variables': self.variables,
            'sets': self.sets,
            'input_length': self.input_length,
            'total_samples': self.total_samples,
            'type': self.type,
        }

    #
    # Loads details from details file (info.json)
    #
    #   Parameters:
    #       id: <string> - dataset id to use (in Datasets folder)
    #
    def loadDetails(self):

        if not os.path.isfile(self.DETAILS_FILE):
            self.LOGGER.logError("Could not access details file for dataset <{}>".format(self.datasetID))
            return False

        with open(self.DETAILS_FILE) as detailsFile:

            # Parse json into dict
            details = json.load(detailsFile)
            detailsFile.close()

            if not Safe.keysInDict(details, self.EXPECTED_DETAILS):
                raise Exception("Insufficient details specified for dataset {}!".format(self.datasetID))

            # Do for expected details
            for key in self.EXPECTED_DETAILS:
                self[key] = details[key]

        return True

    #
    # Loads the dataset as tf.data input pipeline
    #
    def loadDataset(self, batch_size=16, prefetch=32, shuffle=True):

        # Define empty dict
        datasets = {}

        # Check out all sets
        for setName in self.sets:

            # Load record paths from numpy file
            records = np.load(self.DATASET_DIR + "{}.npy".format(setName))

            # Define the dataset using data generator function
            dataset = tf.data.TFRecordDataset(records)

            # Parse the records using parse functions
            dataset = dataset.map(self.parse_record)

            # Normalize elements
            dataset = dataset.map(self.normalize_data)

            # Batch elements
            dataset = dataset.batch(batch_size)

            # Shuffle dataset if specified
            if shuffle:
                dataset = dataset.shuffle(buffer_size=len(records)/batch_size + 10)

            # Makes sure at least (X) fetches are readily available
            dataset = dataset.prefetch(prefetch)

            # Calculate the length of the dataset
            length = int(np.ceil([len(records) / batch_size])[0])

            datasets[setName] = (dataset, length)

        return datasets

    #
    # Tries to generate dataset directories
    #
    def generateDirectories(self, sets):
        try:
            # Create base dataset dir
            os.mkdir(self.DATASET_DIR)

            # Create a dir for each dataset
            for setName in sets:
                # Make sure not 0 split
                if sets[setName] != 0:
                    os.mkdir(self.DATASET_DIR + setName)

        except OSError as e:
            self.LOGGER.log("Could not create dataset directories!")
            raise e

    # Parsing record function for datasets
    @abc.abstractmethod
    def parse_record(self, example):
        pass

    @abc.abstractmethod
    def normalize_data(self, x, y):
        return x, y

    # Set item for dict-like access
    def __setitem__(self, key, value):
        setattr(self, key, value)


    # #
    # # Adds a specific entry to dataset as tfrecord
    # #
    # def addToDataset(self, data, mode, num):
    #
    #     # Define features dict
    #     features = {}
    #
    #     # For each variable defined
    #     for var in self.variables:
    #         # Make sure var is defined in data
    #         if var in data:
    #             # Convert to feature for tfrecord format and add to features dict
    #             features[var] = tf.train.Feature(int64_list=tf.train.Int64List(value=data[var]))
    #
    #     # Define example protobuf with defined features
    #     example = tf.train.Example(features=tf.train.Features(feature=features))
    #
    #     train_key = Safe.whichKeyInDict(mode, self.TRAINING_KEYS)
    #     test_key = Safe.whichKeyInDict(mode, self.TEST_KEYS)
    #     validation_key = Safe.whichKeyInDict(mode, self.VALIDATION_KEYS)
    #     holdout_key = Safe.whichKeyInDict(mode, self.HOLDOUT_KEYS)
    #
    #     if train_key:
    #         record_file_name = self.DATASET_DIR + train_key + "/{}.tfrecord".format(num)
    #
    #     # Open tfrecord writer and write tf record to file
    #     with tf.python_io.TFRecordWriter(record_file_name) as writer:
    #         writer.write(example.SerializeToString())
