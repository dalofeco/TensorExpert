'''
Dataset.py by Dalofeco

The DatasetHelper class connects to the MongoDB and reshapes 
the data to be usable in the training process.

March 2018
'''

import os
import time
import numpy as np
import tensorflow as tf
from Constants.Exchanges import Exchanges
from Databases.CryptoMongoHelper import CryptoMongoHelper
from utils.Logger import Logger
from utils import Safe
from tqdm import tqdm


#
# Dataset class for building dataset and providing
#   tf.data.Dataset datasets for use in training and testing
#
class Dataset:

    # Constructor function defines database helper for
    # supplied exchange 
    #
    #   Parameters:
    #       name: <string> - dataset name to use (in Datasets folder)
    #
    def __init__(self, name):
        
        # Define a logger
        self.LOGGER = Logger("Dataset")
        
        # Save name
        self.NAME = name
        
        # Define datasets base path
        self.BASE_PATH = os.getcwd() + "/Datasets/Datasets/"
        
        # Define the dataset directory
        self.DATASET_DIR = self.BASE_PATH + self.NAME + "/"
        self.TRAINING_DIR = self.DATASET_DIR + "training/"
        self.VALIDATION_DIR = self.DATASET_DIR + "validation/"

    #
    # Tries to generate dataset directories
    #
    def generateDirectories(self):
    
        # Must be able to create all directories
        try:
            os.mkdir(self.DATASET_DIR)
            os.mkdir(self.TRAINING_DIR)
            os.mkdir(self.VALIDATION_DIR)
                    
        except OSError as e:
            self.LOGGER.log("Could not create dataset directories!")
            raise e


# General sequence dataset creation
class SequenceDataset(Dataset):

    # Constructor
    def __init__(self, name):

        # Superclass constructor
        super().__init__(name)

        # Create logger instance
        self.LOGGER = Logger("SequenceDataset" + str(name))

