'''
Dataset.py by Dalofeco

The DatasetHelper class connects to the MongoDB and reshapes 
the data to be usable in the training process.

February 2019
'''

import numpy as np
import tensorflow as tf

from utils.Logger import Logger

import abc


#
# Dataset class for building dataset and providing
#   tf.data.Dataset datasets for use in training and testing
#
class Dataset:
    # Define acceptable keys for dataset sets
    TRAINING_KEYS = ['startTrainer', 'training']
    VALIDATION_KEYS = ['validation', 'dev']
    TEST_KEYS = ['test']
    HOLDOUT_KEYS = ['holdout']

    # Define expected details for datasets (extend these if adding variables)
    EXPECTED_DETAILS = [
        "dataset_id", "name", "author", "description", "date", "size",
        "variables", "sets", "input_length", "total_samples", "type",
    ]
    EXPECTED_CREATE_DETAILS = [
        "name", "dataset_id", "author", "description", "variables", "type",
    ]

    # Constructor function defines database helper for
    # supplied exchange 
    #
    #   Parameters:
    #       id: <string> - dataset id to use (in Datasets folder)
    #
    def __init__(self, dataset_id, author, details=None):

        # Define a logger
        self.LOGGER = Logger("Dataset")

        # Save dataset id and author
        self.dataset_id = dataset_id
        self.author = author
        self.dataset = {}

        # Make sure details are supplied
        if details:

            # Fill dataset dict with expected details or None if not present
            for key in self.EXPECTED_DETAILS:
                if key in details:
                    self.dataset[key] = details[key]
                else:
                    self.dataset[key] = None

        # No details supplied
        else:

            # Create empty values for defined keys
            for key in self.EXPECTED_DETAILS:
                self.dataset[key] = None

    #
    # Gets the summary of dataset details
    #
    def summary(self):
        summary = {}
        for key in self.EXPECTED_DETAILS:
            summary[key] = self.dataset[key]

        return summary

        # return {
        #     'dataset_id': self.dataset['datasetID'],
        #     'name': self.dataset['name'],
        #     'author': self.dataset['author'],
        #     'description': self.dataset['description'],
        #     'date': self.dataset['date'],
        #     'size': self.dataset['size'],
        #     'variables': self.dataset['variables'],
        #     'sets': self.dataset['sets'],
        #     'input_length': self.dataset['input_length'],
        #     'total_samples': self.dataset['total_samples'],
        #     'type': self.dataset['type'],
        # }

    #
    # Loads the dataset as tf.data input pipeline
    #
    def loadDataset(self, batch_size=16, prefetch=32, shuffle=True):

        # Define dataset dir
        dataset_dir = 'Datasets/Datasets/' + self.dataset_id + '/'

        # Define empty dict
        datasets = {}

        # Check out all sets
        for setName in self.dataset['sets']:

            # Make sure set is not 0%
            if self.dataset['sets'][setName] != 0:

                # Load record paths from numpy file
                records = np.load(dataset_dir + "{}.npy".format(setName))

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
                    dataset = dataset.shuffle(buffer_size=int(len(records) / batch_size + 10))

                # Makes sure at least (X) fetches are readily available
                dataset = dataset.prefetch(prefetch)

                # Calculate the length of the dataset
                length = int(np.ceil([len(records) / batch_size])[0])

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
