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
    
    
#
# DNN Trainer Subclass
#
class DNNTrainer(Trainer):
    
    #
    # Constructor
    #
    def __init__(self, name):

        # Call superclass constructor
        super().__init__(name)
        
        # Define logger instance
        self.LOGGER = Logger("DNNTrainer")
        
        # Create dnn model class
        self.model = SequentialModel()

        # Define dataset
        self.dataset = TimeSeriesDataset(name)

        # Initialize other inner class variables to nothing
        self.startTime = None

    # Method to initiate training process
    def train(self, epochs=50):

        # Performance metrics
        self.startTime = time.time()
        self.LOGGER.log("---------------------------------------------------------")
        self.LOGGER.log("-- Starting DNN Training - {0} Epochs - {1} Dataset --".format(epochs, self.name))
        self.LOGGER.log("---------------------------------------------------------")
        
        # Define tensorflow session
        with tf.Session() as sess:

            # Load dataset
            datasetSets = self.dataset.loadDataset()
            datasetDetails = self.dataset.summary()

            input_length = datasetDetails['input_length']

            # # Iterate through sets
            # for setName in datasetSets:
            #
            #     # Generate dataset and get their lengths
            #     data, data_length = datasetSets[setName]

            # # Extract train and test data and their lengths
            # (train_data, test_data) = data
            # (train_length, test_length) = data_length

            # Find out which sets are specified
            train_key = Safe.whichKeyInDict(datasetSets, Dataset.TRAINING_KEYS)
            validation_key = Safe.whichKeyInDict(datasetSets, Dataset.VALIDATION_KEYS)
            test_key = Safe.whichKeyInDict(datasetSets, Dataset.TEST_KEYS)
            holdout_key = Safe.whichKeyInDict(datasetSets, Dataset.HOLDOUT_KEYS)

            # Generate model
            model = self.model.generateModel(input_length)

            # Print model summary
            model.summary()

            # Define all training and testing data in this object
            history = {
                "training": {
                    'loss': [],
                    'acc': [],
                    'mae': []
                },
                "testing": {
                    'loss': [],
                    'acc': [],
                    'mae': [],
                }
            }

            #
            #################
            # TRAINING MODE #
            #################
            #
            if train_key:

                # Extract dataset and its length and make an initializable iterator
                train_dataset, train_length = datasetSets[train_key]
                train_iterator = train_dataset.make_initializable_iterator()

                # Training Loop
                # Iterate for each epoch
                for i in range(0, epochs):

                    # Initialize dataset (restart to first data point)
                    sess.run(train_iterator.initializer)

                    count = 0

                    # prices_train, future_train = train_iterator.get_next()

                    # Get next data sample
                    # = sess.run(train_iterator.get_next())

                    # Fit model and save history data
                    metrics = model.fit(train_iterator,
                                        epochs=1,
                                        steps_per_epoch=int(train_length),
                                        verbose=0)
                    count = count + 1

                    # Save history values for training visualization
                    history['training']['loss'].append(metrics.history['loss'][0])
                    history['training']['acc'].append(metrics.history['acc'][0])
                    history['training']['mae'].append(metrics.history['mean_absolute_error'][0])

                    # Log epoch progress
                    self.LOGGER.log("Epoch {0:02d}: - Loss: {1:.5f} - MAE: {2:.5f} - Acc: {3:.5f} - Sample Count: {4}"
                                    .format(i, history['training']['loss'][i],
                                            history['training']['mae'][i] * 20000,
                                            history['training']['acc'][i],
                                            count)
                                    )
            else:
                self.LOGGER.log("No TRAIN set specified!")

            #
            #############
            # TEST MODE #
            #############
            #
            if test_key:

                # Divide test set into 8 timesteps for graphing
                test_timesteps = 8

                # Extract dataset and its length and make an initializable iterator
                test_dataset, test_length = datasetSets[test_key]
                test_iterator = test_dataset.make_initializable_iterator()

                # Initialize test dataset iterator
                sess.run(test_iterator.initializer)

                # Testing Loop
                # Iterate for each epoch
                for i in range(0, test_timesteps):

                    # Make test predictions and save metrics
                    metrics = model.evaluate(test_iterator,
                                             steps=test_length/test_timesteps,
                                             verbose=0)

                    # Save to history object
                    history['testing']['loss'].append(metrics[0])
                    history['testing']['acc'].append(metrics[2])
                    history['testing']['mae'].append(metrics[3])

            else:
                self.LOGGER.log("No TEST set specified!")

            #
            ###################
            # VALIDATION MODE #
            ###################
            #
            if validation_key:
                pass
            else:
                self.LOGGER.log("No VALIDATION/DEV set specified!")

            #
            ################
            # HOLDOUT MODE #
            ################
            #
            if holdout_key:
                pass
            else:
                self.LOGGER.log("No HOLDOUT set specified!")

            #
            # Print metrics summary from history
            self.metricsSummary(history)

            # Generate plots from history
            self.plotHistory(history)

    #
    # Plots the training history object into matplotlib graphs
    #
    @staticmethod
    def plotHistory(history):

        #
        # Training Data Plot
        #
        plt.figure("Training Data")
        plt.subplot(211)
        plt.xlabel('Iterations')
        plt.ylabel('Accuracy')
        plt.plot(
            range(0, len(history['training']['acc'])),
            np.array(history['training']['acc']),
            label='Accuracy'
        )
        plt.legend()
        # plt.ylim([0, 5])

        plt.subplot(212)
        plt.xlabel('Iterations')
        plt.ylabel('Train Loss (MSE)')
        plt.plot(
            range(0, len(history['training']['loss'])),
            np.array(history['training']['loss']),
            label='Train Loss (MSE)'
        )
        plt.legend()
        # plt.ylim([0, 5])
        # plt.show()

        #
        # Testing Data Plot
        #
        plt.figure("Testing Data")
        plt.subplot(211)
        plt.xlabel('Epoch')
        plt.ylabel('Accuracy')
        plt.plot(
            range(0, len(history['testing']['acc'])),
            np.array(history['testing']['acc']),
            label='Accuracy'
        )
        plt.legend()
        # plt.ylim([0, 5])

        plt.subplot(212)
        plt.xlabel('Epoch')
        plt.ylabel('Testing Loss (MSE)')
        plt.plot(
            range(0, len(history['testing']['loss'])),
            np.array(history['testing']['loss']),
            label='Testing Loss (MSE)'
        )
        plt.legend()
        # plt.ylim([0, 5])

        plt.show()

    #
    # Print a summary of the metrics results
    #
    def metricsSummary(self, history):
        
        # Calculate metrics
        metrics = self.calculateMetrics(history)
        elapsedTime = time.time() - self.startTime
        
        # Calculate hrs, mins, secs
        hours = int(elapsedTime // 3600)
        minutes = int((elapsedTime - (hours * 3600)) // 60)
        seconds = int(elapsedTime - (hours * 3600) - (minutes * 60))
        
        # And log them
        self.LOGGER.log("-----------------------------------------------")
        self.LOGGER.log("------------ DNN Training Results ------------ ")
        self.LOGGER.log("-----------------------------------------------")
        self.LOGGER.log("-------- Time Elapsed {0:02d}:{1:02d}:{2:02d} (h/m/s) --------".format(hours, minutes, seconds))
        self.LOGGER.log("-----------------------------------------------")
        self.LOGGER.log("-- Train Average Accuracy    : {:.3f}%".format(metrics['train_accuracy']*100))
        self.LOGGER.log("-- Train Avg Acc Efficiency  : {:.3f}%".format(metrics['accuracy_efficiency']*100))
        self.LOGGER.log("-- Train Avg Loss (MSE)      : {:.2f}".format(metrics['train_loss']))
        self.LOGGER.log("-- Train Avg Loss (MAE)      : {:.2f}%".format(metrics['train_mae']*20000))
        self.LOGGER.log("-- Train Avg Loss Efficiency : {:.3f}%".format(metrics['loss_efficiency']*100))
        self.LOGGER.log("-- Testing Avg Loss (MSE)    : {:.2f}".format(metrics['test_loss']))
        self.LOGGER.log("-----------------------------------------------")

        return
