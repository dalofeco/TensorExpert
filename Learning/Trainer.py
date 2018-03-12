'''
Trainer.py by Dalofeco

The Trainer class provides the capability of training an LSTM model using
TensorFlow and the data collected by Agents.

March 2018
'''

import tensorflow as tf
from sklearn.model_selection import train_test_split
from tflearn.data_utils import to_categorical
import matplotlib.pyplot as plt

import numpy as np
from collections import deque

import time
import os, sys, pickle
from tqdm import tqdm

from utils import Safe
from utils import TFUtils

class LSTMTrainer():
    
    # Constructor
    def __init__(self, modelVersion, exchanges, currencyPair):
        
        # Initialize as class variables
        self.tf_files_dir = "../Models/tf_files-v{0}/".format(modelVersion)
        self.dataset_dir = self.tf_files_dir + 'dataset'
        self.modelVersion = modelVersion;
        
        # Define dataset helper
        self.datasetHelper = DatasetHelper(exchanges, currencyPair)
        
    
    def train(self):
        
        # Log
        print("Initiating LSTM training...")
        
        # Performance metrics
        start = time.time()
        
        # Training checkpoints
        CHECKPOINT_PATH = self.tf_files_dir + "checkpoints/"
        
        
        