'''
Dataset.py by Dalofeco

The DatasetHelper class connects to the MongoDB and reshapes 
the data to be usable in the training process.

February 2019
'''

import numpy as np
import tensorflow as tf

from utils.Logger import Logger
from utils.TEBaseClass import TEBaseClass

import abc


#
# Dataset class for building dataset and providing
#   tf.data.Dataset datasets for use in training and testing
#
class Dataset(TEBaseClass):

    # Define acceptable keys for dataset sets
    TRAINING_KEYS = ['train', 'training']
    VALIDATION_KEYS = ['validation', 'dev']
    TEST_KEYS = ['test']
    HOLDOUT_KEYS = ['holdout']

    # Define expected attributes
    EXPECTED_ATTRIBUTES = ["dataset_id"]

    # Define expected details for datasets (extend these if adding variables)
    EXPECTED_DETAILS = [
        "dataset_id", "name", "author", "description", "date", "size",
        "variables", "sets", "input_length", "total_samples", "type",
    ]
    EXPECTED_GENERATE_DETAILS = [
        "dataset_id", "name", "author", "description", "date", "variables", "type",
    ]

    # Constructor function defines database helper for
    # supplied exchange 
    #
    #   Parameters:
    #       id: <string> - dataset id to use (in Datasets folder)
    #
    def __init__(self, dataset_id, details=None):

        # Call superclass constructor to load details
        super().__init__(details)

        # Define a logger
        self.LOGGER = Logger("Dataset")

        # Save dataset id and author
        self.dataset_id = dataset_id

    #
    # Loads the dataset as tf.data input pipeline
    #
    def loadDataset(self, batch_size=16, prefetch=32, shuffle=True):

        # Define dataset dir
        dataset_dir = 'Datasets/Datasets/' + self.dataset_id + '/'

        # Define empty dict
        datasets = {}

        # Check out all sets
        for setName in self.details['sets']:

            # Make sure set is not 0%
            if self.details['sets'][setName] != 0:

                # Load record paths from numpy file
                records = np.load(dataset_dir + "{}.npy".format(setName))

                # Define the dataset using data generator function
                dataset = tf.data.TFRecordDataset(records)

                # Parse the records using parse functions
                dataset = dataset.map(self.parse_record)

                # Normalize elements
                dataset = dataset.map(self.normalize_data)

                # Batch elements
                dataset = dataset.batch(batch_size, drop_remainder=True)

                # Shuffle dataset if specified
                if shuffle:
                    dataset = dataset.shuffle(buffer_size=int(len(records) / batch_size))

                # Makes sure at least (X) fetches are readily available
                dataset = dataset.prefetch(prefetch)

                # Calculate the length of the dataset
                length = int(np.floor([len(records) / batch_size])[0])

                datasets[setName] = (dataset, length)

        return datasets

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
