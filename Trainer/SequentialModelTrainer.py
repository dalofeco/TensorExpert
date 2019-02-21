import asyncio

import tensorflow as tf
import numpy as np
import time

from utils import Safe
from utils.Logger import Logger
import matplotlib.pyplot as plt
from Datasets.Dataset import Dataset
from Models.ModelManager import ModelManager
from Datasets.DatasetManager import DatasetManager
from Models.SequentialModel import SequentialModel
from Datasets.TimeSeriesDataset import TimeSeriesDataset
from Trainer.Trainer import Trainer


#
# SequentialModelTrainer class declaration
#
class SequentialModelTrainer(Trainer):
    # Define new expected details
    EXPECTED_DETAILS = Trainer.EXPECTED_DETAILS

    #
    def __init__(self, trainer_id, details):
        """Constructor for SequentialModelTrainer must include trainer_id and all details"""

        # Call superclass constructor which loads self.details
        super().__init__(trainer_id, details)

        # Define logger instance
        self.LOGGER = Logger("SequentialModelTrainer")

        # Make sure model and dataset are specified as details
        if self.details['model_id'] and self.details['dataset_id']:

            # Save model and dataset
            self.model = ModelManager.loadModel(self.details['model_id'])
            self.dataset = DatasetManager.loadDataset(self.details['dataset_id'])

        else:
            self.model = None
            self.dataset = None
            raise Exception("Dataset or model could not be loaded!")

        # Initialize other inner class variables to nothing
        self.startTime = None

    #
    async def train(self, epochs=50):
        """ Method to initiate training process.

            Parameters:
                epochs <integer>: number of epochs to train for
        """

        # Make sure model and dataset are specified and loaded
        if not (self.dataset and self.model):
            self.LOGGER.logError("Dataset or model not loaded!")
            return False

        # Sleep for a second, give time to respond
        await asyncio.sleep(0.5)

        # Define training started
        self.training = True

        # Performance metrics
        self.startTime = time.time()
        await self.log("----------------------------------------------------------------")
        await self.log("-- Starting {0} Training - {1} Epochs - {2} Dataset --".format(self.details['name'],
                                                                                       epochs,
                                                                                       self.dataset.details['name']))
        await self.log("----------------------------------------------------------------")

        # Define tensorflow session
        with tf.Session() as sess:

            # Get model specified batch size
            batch_size = self.model.details['batch_size']

            # Load dataset and its details
            dataset_sets = self.dataset.loadDataset(batch_size)
            dataset_details = self.dataset.details

            # Find out which sets are specified
            train_key = Safe.whichKeyInDict(dataset_sets, Dataset.TRAINING_KEYS)
            validation_key = Safe.whichKeyInDict(dataset_sets, Dataset.VALIDATION_KEYS)
            test_key = Safe.whichKeyInDict(dataset_sets, Dataset.TEST_KEYS)
            holdout_key = Safe.whichKeyInDict(dataset_sets, Dataset.HOLDOUT_KEYS)

            # Generate model and get it
            self.model.generateModel()
            model = self.model.model

            # Print model summary
            model.summary(print_fn=lambda x: asyncio.ensure_future(self.log(x)))

            # Wait to send summary
            await asyncio.sleep(0.05)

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
                train_dataset, train_length = dataset_sets[train_key]
                train_iterator = train_dataset.make_initializable_iterator()

                # Initialize dataset (restart to first data point)
                sess.run(train_iterator.initializer)
                dadad = sess.run(train_iterator.get_next())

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
                    await self.log("Epoch {0:02d}: - Loss: {1:.5f} - MAE: {2:.5f} - Acc: {3:.5f} - Sample Count: {4}"
                                   .format(i, history['training']['loss'][i],
                                           history['training']['mae'][i] * 20000,
                                           history['training']['acc'][i],
                                           count)
                                   )

                    # Sleep for a bit
                    await asyncio.sleep(0.1)

            else:
                await self.log("No TRAIN set specified!")

            #
            #############
            # TEST MODE #
            #############
            #
            if test_key:

                # Divide test set into 8 timesteps for graphing
                test_timesteps = 8

                # Extract dataset and its length and make an initializable iterator
                test_dataset, test_length = dataset_sets[test_key]
                test_iterator = test_dataset.make_initializable_iterator()

                # Initialize test dataset iterator
                sess.run(test_iterator.initializer)

                # Testing Loop
                # Iterate for each epoch
                for i in range(0, test_timesteps):
                    # Make test predictions and save metrics
                    metrics = model.evaluate(test_iterator,
                                             steps=test_length / test_timesteps,
                                             verbose=0)

                    # Save to history object
                    history['testing']['loss'].append(metrics[0])
                    history['testing']['acc'].append(metrics[2])
                    history['testing']['mae'].append(metrics[3])

            else:
                await self.log("No TEST set specified!")

            #
            ###################
            # VALIDATION MODE #
            ###################
            #
            if validation_key:
                pass
            else:
                await self.log("No VALIDATION/DEV set specified!")

            #
            ################
            # HOLDOUT MODE #
            ################
            #
            if holdout_key:
                pass
            else:
                await self.log("No HOLDOUT set specified!")

            #
            # Print metrics summary from history
            await self.metricsSummary(history)

            # Generate plots from history
            # self.plotHistory(history)

        self.training = False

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
    async def metricsSummary(self, history):

        # Calculate metrics
        metrics = self.calculateMetrics(history)
        elapsedTime = time.time() - self.startTime

        # Calculate hrs, mins, secs
        hours = int(elapsedTime // 3600)
        minutes = int((elapsedTime - (hours * 3600)) // 60)
        seconds = int(elapsedTime - (hours * 3600) - (minutes * 60))

        # And log them
        await self.log("-----------------------------------------------")
        await self.log("------------ DNN Training Results ------------ ")
        await self.log("-----------------------------------------------")
        await self.log(
            "-------- Time Elapsed {0:02d}:{1:02d}:{2:02d} (h/m/s) --------".format(hours, minutes, seconds))
        await self.log("-----------------------------------------------")
        await self.log("-- Train Average Accuracy    : {:.3f}%".format(metrics['train_accuracy'] * 100))
        await self.log("-- Train Avg Acc Efficiency  : {:.3f}%".format(metrics['accuracy_efficiency'] * 100))
        await self.log("-- Train Avg Loss (MSE)      : {:.2f}".format(metrics['train_loss']))
        await self.log("-- Train Avg Loss (MAE)      : {:.2f}%".format(metrics['train_mae'] * 20000))
        await self.log("-- Train Avg Loss Efficiency : {:.3f}%".format(metrics['loss_efficiency'] * 100))
        await self.log("-- Testing Avg Loss (MSE)    : {:.2f}".format(metrics['test_loss']))
        await self.log("-----------------------------------------------")

        return
