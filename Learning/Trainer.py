'''
Trainer.py by Dalofeco

The Trainer class provides the capability of training an LSTM model using
TensorFlow and the data collected by Agents.

March 2018
'''

import matplotlib.pyplot as plt

import tensorflow as tf
from tensorflow import keras
import numpy as np
from collections import deque

import time
import os, sys, pickle
from tqdm import tqdm

from utils import Safe
from utils.Logger import Logger

from Learning.DatasetHelper import DatasetHelper
from Learning.Models import DNNModel

#
# Base Trainer Class
class Trainer():
    
    # Constructor
    def __init__(self, modelVersion, exchange, currencyPair):
        
        # Initialize as class variables
        self.tf_files_dir = "../Models/tf_files-v{0}/".format(modelVersion)
        self.dataset_dir = self.tf_files_dir + 'dataset'
        self.modelVersion = modelVersion;
        
        # Define logger instance
        self.LOGGER = Logger("Trainer")
        
        # Define dataset helper
        self.datasetHelper = DatasetHelper(exchange, currencyPair)
        
        # Call subclass constructor
        self.constructor()
        
    #    
    # Overrideable constructor for subclasses
    #
    def constructor(self):
        pass
        
    
    # 
    ## Calculates average metrics from history
    #
    def calculateMetrics(self, history):
        
        # Define metrics object
        metrics = {}
        
        # Get accuracy averages
        metrics['train_accuracy'] = np.mean(history['training']['acc'])
        metrics['test_accuracy'] = np.mean(history['testing']['acc'])

        # Get loss averages
        metrics['train_loss'] = np.mean(history['training']['loss'])
        metrics['test_loss'] = np.mean(history['testing']['loss'])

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
    # Subclass constructor
    #
    def constructor(self):
        
        # Define logger instance
        self.LOGGER = Logger("DNNTrainer")
        
        # Create dnn model class
        self.model = DNNModel()
    
    
    # Method to initiate training process
    def train(self, epochs, hours_lookback):
        
        # Performance metrics
        self.startTime = time.time()
        self.LOGGER.log("-------------------------------------------------", True)
        self.LOGGER.log("Starting DNN Training - {0} Epochs - {1} Hours".format(epochs, hours_lookback), True)
        self.LOGGER.log("-------------------------------------------------", True)
        
        # Define time interval
        interval = [time.time()-3600*hours_lookback, time.time()]
        
        # Define tensorflow session
        with tf.Session() as sess:
            
            # Generate dataset for given interval
            train_data, test_data, input_length = self.datasetHelper.generateDataset(interval)
            
            # Define an initializable iterator
            train_iterator = train_data.make_initializable_iterator()
            test_iterator = test_data.make_initializable_iterator()
            
            # Get inputs and outputs for iterations
            # prices_data, future_data = train_iterator.get_next()
            
            # Generate model
            model = self.model.generateModel(input_length)
            
            # Print model summary
            model.summary()
            
            
            # Define all training and testing data in this object
            history = {
                "training": {
                    'loss': [],
                    'acc': []
                },
                "testing": {
                    'loss': [],
                    'acc': []
                }
            }
            
            # Iterate for each epoch
            for i in range(0, epochs):

                # Initialize dataset (restart to first data point)
                sess.run(train_iterator.initializer)
                
                count = 0;

                # Loop through dataset for training
                while True:
                    
                    try:
                        (prices_train, future_train) = sess.run(train_iterator.get_next())
                                                
                        # Fit model and save history data
                        metrics = model.fit(prices_train, future_train, epochs=1, steps_per_epoch=input_length, verbose=0)
                        
                        count = count + 1
                        
                        # Save history values for training visualization
                        history['training']['loss'].append(metrics.history['loss'][0])
                        history['training']['acc'].append(metrics.history['acc'][0])
                        
                    # Stop when end of dataset
                    except tf.errors.OutOfRangeError:
                        break
                        
                # Log epoch progress
                self.LOGGER.log("Epoch {0:02d}: - Loss: {1:.5f} - Acc: {2:.5f} - Count: {3}".format(i, np.mean(history['training']['loss']), np.mean(history['training']['acc']), count), True)
                    
            
            # Testing loop
            # Iterate for each epoch
            for i in range(0, epochs):
            
                # Initialize test dataset iterator
                sess.run(test_iterator.initializer)

                # Loop through test dataset
                while True:
                    try:

                        # Get next test data
                        (prices_test, future_test) = sess.run(test_iterator.get_next())

                        # Make test predictions and save metrics
                        metrics = model.evaluate(prices_test, future_test)

                        # Save to history object
                        history['testing']['loss'].append(metrics[0])
                        history['testing']['acc'].append(metrics[2])


                    except tf.errors.OutOfRangeError:
                        break
                    
                    
            # Print metrics summary from history
            metrics = self.metricsSummary(history)
                    
                
                 
            ## Training Data Plot
            
            plt.figure("Training Data")
            plt.subplot(211)
            plt.xlabel('Iterations')
            plt.ylabel('Accuracy')
            plt.plot(range(0,len(history['training']['acc'])), np.array(history['training']['acc']), label='Accuracy')
            plt.legend()
            #plt.ylim([0, 5])
            
            plt.subplot(212)
            plt.xlabel('Iterations')
            plt.ylabel('Train Loss (MSE)')
            plt.plot(range(0,len(history['training']['loss'])), np.array(history['training']['loss']), label='Train Loss (MSE)')
            plt.legend()
            #plt.ylim([0, 5])
            #plt.show()
            
            
            #
            ## Testing Data Plot
            #
            plt.figure("Testing Data")
            plt.subplot(211)
            plt.xlabel('Epoch')
            plt.ylabel('Accuracy')
            plt.plot(range(0,len(history['testing']['acc'])), np.array(history['testing']['acc']), label='Accuracy')
            plt.legend()
            #plt.ylim([0, 5])
            
            plt.subplot(212)
            plt.xlabel('Epoch')
            plt.ylabel('Testing Loss (MSE)')
            plt.plot(range(0,len(history['testing']['loss'])), np.array(history['testing']['loss']), label='Testing Loss (MSE)')
            plt.legend()
            #plt.ylim([0, 5])
            plt.show()
            
            

    #
    ## Print a summary of the metrics results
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
        self.LOGGER.log("-----------------------------------------------", True)
        self.LOGGER.log("------------ DNN Training Results ------------ ", True)
        self.LOGGER.log("-----------------------------------------------", True)
        self.LOGGER.log("-------- Time Elapsed {0:02d}:{1:02d}:{2:02d} (h/m/s) --------".format(hours, minutes, seconds))
        self.LOGGER.log("-----------------------------------------------", True)
        self.LOGGER.log("-- Train Average Accuracy    : {:.3f}%".format(metrics['train_accuracy']*100), True)
        self.LOGGER.log("-- Train Avg Acc Efficiency  : {:.3f}%".format(metrics['accuracy_efficiency']*100), True)
        self.LOGGER.log("-- Train Avg Loss (MSE)      : {:.2f}".format(metrics['train_loss']), True)
        self.LOGGER.log("-- Train Avg Loss Efficiency : {:.3f}%".format(metrics['loss_efficiency']*100), True)
        self.LOGGER.log("-- Testing Average Accuracy  : {:.3f}%".format(metrics['test_accuracy']*100), True)
        self.LOGGER.log("-- Testing Avg Loss (MSE)    : {:.2f}".format(metrics['test_loss']), True)
        self.LOGGER.log("-----------------------------------------------", True)

        return
        
        
        