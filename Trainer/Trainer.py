'''
Trainer.py by Dalofeco

The Trainer class provides the capability of training an LSTM model using
TensorFlow and the data collected by Agents.

March 2018
'''

import matplotlib.pyplot as plt
import tensorflow as tf
import numpy as np
import time
import asyncio

from utils import Safe
from utils.Logger import Logger
from Datasets.Dataset import Dataset
from Models.SequentialModel import SequentialModel
from Datasets.TimeSeriesDataset import TimeSeriesDataset


#
# Base Trainer Class
#
class Trainer:

    # Define expected details
    EXPECTED_DETAILS = ['trainer_id', 'author', 'name', 'dataset_id', 'model_id', 'type']
    EXPECTED_CREATE_DETAILS = ['trainer_id', 'author', 'name', 'dataset_id', 'model_id', 'type']
    
    # Constructor
    def __init__(self, trainer_id, details=None):
        
        # Define logger instance
        self.LOGGER = Logger("Trainer")

        # Save name
        self.trainer_id = trainer_id
        self.details = {}

        # Make sure details are supplied
        if details:

            # Fill details dict with expected details
            for key in self.EXPECTED_DETAILS:
                if key in details:
                    self.details[key] = details[key]
                else:
                    self.details[key] = None

        # Details not supplied
        else:
            for key in self.EXPECTED_DETAILS:
                self.details[key] = None

        # Define logging support for socket
        self.socket = None
        self.logMessages = []

    #
    # Logging function
    #
    def log(self, message):

        # Add log message to local list
        self.logMessages.append(str(message) + '\n')

        # Ff socket specified, send message through it
        if self.socket:
            asyncio.ensure_future(self.socket.write_message(message))

        # And log message normally
        self.LOGGER.log(message)

    #
    # Dump logs into string
    #
    def getLogs(self):

        logs = ""

        for line in self.logMessages:
            logs += line

        return logs

    #
    # Export details into dict for saving
    #
    def export(self):

        # Define empty summary
        summary = {}

        # Add each expected key
        for key in self.EXPECTED_DETAILS:
            summary[key] = self.details[key]

        # Add trainer id to exported summary
        summary['trainer_id'] = self.trainer_id

        return summary

    # 
    # Calculates average metrics from history
    #
    @staticmethod
    def calculateMetrics(history):
        
        # Define metrics object
        metrics = dict()
        
        # Get accuracy averages
        metrics['train_accuracy'] = np.mean(history['training']['acc'])
        metrics['test_accuracy'] = np.mean(history['testing']['acc'])

        # Get loss averages
        metrics['train_loss'] = np.mean(history['training']['loss'])
        metrics['test_loss'] = np.mean(history['testing']['loss'])

        # Get mae averages
        metrics['train_mae'] = np.mean(history['training']['mae'])
        metrics['test_mae'] = np.mean(history['testing']['mae'])

        # Metric efficiency
        accuracy_efficiency = []
        loss_efficiency = []
        
        # Get acc and loss arrays
        acc = history['training']['acc']
        loss = history['training']['loss']
        
        # Iterate through metrics with index 
        for i in range(0, len(history['training']['acc'])-1):

            # Calculate percentage change as efficiency if not dividing by 0            
            if acc[i] != 0:
                accuracy_efficiency.append((acc[i+1] - acc[i]) / acc[i])
            
            # Calculate percent change as efficiency if not dividing by 0
            if loss[i] != 0:
                loss_efficiency.append((loss[i+1] - loss[i])/loss[i])

        # Calculate means
        metrics['accuracy_efficiency'] = np.mean(accuracy_efficiency)
        metrics['loss_efficiency'] = (np.mean(loss_efficiency)*(-1))
        
        return metrics
    
