'''
TimeSeriesDataset.py by Dalofeco

An abstract time series dataset class that connects to create tf.data api datasets.

February 2019
'''

import tensorflow as tf
import numpy as np

from Datasets.Dataset import Dataset
from utils.Logger import Logger
from utils import Safe
from tqdm import tqdm
import os
import abc
import datetime
import time
import json


#
# General time series dataset abstract class
#
class TimeSeriesDataset(Dataset):

    # Constructor
    def __init__(self, name):

        # Append to expected details before superclass constructor
        self.EXPECTED_DETAILS = self.EXPECTED_DETAILS + ['time_interval']

        # Define new variables before constructor
        self.time_interval = None

        # Superclass constructor
        super().__init__(name)

        # Create logger instance
        self.LOGGER = Logger("TimeSeriesDataset-" + str(name))

        # Set the type of dataset
        self.type = "TimeSeriesDataset"

    #
    # Fetch and generate the dataset from MongoDB server
    #   and save locally for easy usage in training
    #
    #   Parameters:
    #       name: <string> - name for the dataset
    #       author: <string> - author of dataset
    #       variables: <[string]> - variable names in list
    #       time_interval: <[int, int]> - timestamps in seconds for entire dataset
    #       time_range: <int>  -  minutes (x) to include in each sample
    #       lookahead: <int> - minutes for future (y) lookahead (x + lookahead = y)
    #       sets: fraction of dataset used for testing (default of 0.2)
    #             {
    #                 'training': 80,
    #                 'testing': 15,
    #                 'validation': 5,
    #                 'holdout': 0,
    #             }
    #       description: <string> (optional)
    #
    def generateDataset(self,
                        name,
                        author,
                        variables,
                        time_interval,
                        time_range,
                        lookahead,
                        step_size,
                        sets=None,
                        description=""):

        # Make sure the folder does not exist
        if os.path.exists(self.DATASET_DIR):
            self.LOGGER.log("Dataset already exists!", self.name)
            return False

        self.LOGGER.log("Starting time-series dataset creation...")

        generate_start_time = time.time()

        if not sets:
            sets = {
                'training': 80,
                'testing': 15,
                'validation': 5,
                'holdout': 0,
            }

        # Generate directories
        self.generateDirectories(sets)

        # try:

        # Calculate intervals for each set
        # Define input length as difference time range and lookahead overlap
        input_length = time_range - lookahead
        sampleCount = {}

        # Unpack start and end time
        start_time = int(time_interval[0])
        end_time = int(time_interval[1])
        data_time_range = end_time - start_time

        # Get keys for each set
        train_key = Safe.whichKeyInDict(sets, self.TRAINING_KEYS)
        test_key = Safe.whichKeyInDict(sets, self.TEST_KEYS)
        validation_key = Safe.whichKeyInDict(sets, self.VALIDATION_KEYS)
        holdout_key = Safe.whichKeyInDict(sets, self.HOLDOUT_KEYS)

        # Define current time as iterator
        current_time = start_time

        # For each set
        for dataset_key in sets:

            self.LOGGER.log("Processing {} set.".format(dataset_key))
            count = 0

            # Make sure not 0% split
            if sets[dataset_key] != 0:

                # Create files list
                files = []

                # Convert split percentage to decimal
                set_split = sets[dataset_key] / 100

                # Calculate set start and end times
                set_start_time = current_time
                set_end_time = set_start_time + (set_split * data_time_range)
                current_time = set_end_time
                record_file_path = self.DATASET_DIR + dataset_key + "/{}.tfrecord"
                files_file_path = self.DATASET_DIR + dataset_key + ".npy"

                # Traverse the training time range with tqdm progress bar with lookahead steps
                for time_iterator in tqdm(range(int(set_start_time), int(set_end_time), int(step_size * 60))):

                    # Fetch a sample for specified interval
                    sample = self.getDataForInterval(time_iterator,
                                                     time_iterator + ((time_range + lookahead) * 60),
                                                     lookahead,
                                                     input_length)

                    # Make sure sample is valid
                    if sample:

                        # Increment the count
                        count += 1

                        # Define empty features dict for example protobuf
                        features = {}

                        # Iterate through each variable name
                        for var_name in variables:
                            # Convert to feature for tfrecord format and add to dict
                            features[var_name] = tf.train.Feature(int64_list=tf.train.Int64List(value=sample[var_name]))

                        # Define example protobuf with features
                        example = tf.train.Example(features=tf.train.Features(feature=features))

                        # Generate filename for this record
                        record_file_name = record_file_path.format(count)

                        # Open tfrecord writer and write tf record to file
                        with tf.python_io.TFRecordWriter(record_file_name) as writer:
                            writer.write(example.SerializeToString())

                        # Save relative file path to appropriate set
                        files.append(record_file_name)

                    else:
                        # Sample is not valid
                        self.LOGGER.logError("Invalid sample produced!")

                # Save set file names
                np.save(files_file_path, files)

            # Save count of samples
            sampleCount[dataset_key] = count

        # All sets have been processed
        pass

        # Assume no samples
        train_samples = 0
        validation_samples = 0
        test_samples = 0
        holdout_samples = 0

        # Count samples for specified sets
        if train_key:
            train_samples = sampleCount[train_key]
        if validation_key:
            validation_samples = sampleCount[validation_key]
        if test_key:
            test_samples = sampleCount[test_key]
        if holdout_key:
            holdout_samples = sampleCount[holdout_key]

        # Calculate total num of samples
        total_samples = train_samples + validation_samples + test_samples + holdout_samples

        # Set all fields for dataset info summary
        self.name = name
        self.description = description
        self.author = author
        self.date = datetime.datetime.now().strftime("%B %d %Y at %H:%M:%S")
        self.time_interval = time_interval
        self.size = input_length * 8 * total_samples
        self.variables = variables
        self.sets = sets
        self.input_length = input_length
        self.total_samples = total_samples

        # Open details file to write (create mode)
        with open(self.DETAILS_FILE, 'w+') as details_file:

            print(self.summary())
            print(self.time_interval)

            # Get details summary
            details = self.summary()

            # Write details file and close it
            details_file.write(json.dumps(details))
            details_file.close()

        # Calculate generation time
        time_elapsed = time.time() - generate_start_time
        hours = int(time_elapsed // 3600)
        minutes = int((time_elapsed - (hours * 3600)) // 60)
        seconds = int(time_elapsed - (hours * 3600) - (minutes * 60))

        # Log generation success
        self.LOGGER.log("---------------------------------------------------------------------")
        self.LOGGER.log("---------- \"{0}\" dataset has been successfully generated! ----------".format(self.datasetID))
        self.LOGGER.log(
            "------------------------ Time Elapsed: {0:02d}:{1:02d}:{2:02d} ------------------------".format(hours,
                                                                                                             minutes,
                                                                                                             seconds))
        self.LOGGER.log("---------------------------------------------------------------------")
        self.LOGGER.log("----- Train Set: {0:02d}% ------------------ Validation Set: {1:02d}% -----".format(
            int(train_samples / total_samples * 100), int(validation_samples / total_samples * 100)))
        self.LOGGER.log("---- Train Samples: {0:02d} --------------- Validation Samples: {1:02d} ---------".format(
            int(train_samples), int(validation_samples)))
        self.LOGGER.log("----- Test Set: {0:02d}% -------------------- Holdout Set: {1:02d}% -------".format(
            int(test_samples / total_samples * 100), int(holdout_samples / total_samples * 100)))
        self.LOGGER.log("---- Test Samples: {0:02d} ----------------- Holdout Samples: {1:02d} -----".format(
            int(test_samples), int(holdout_samples)))
        self.LOGGER.log(
            "---------------------------------------- Total Samples {0:d} ---------------".format(total_samples))
        self.LOGGER.log(
            "---------------------------------------- Input Length: {0} -----------------".format(input_length))
        self.LOGGER.log("---------------------------------------------------------------------")

    # except Exception as e:
    #     # Log the error
    #     self.LOGGER.logError(e)
    #
    #     # Delete the directory
    #     os.rmdir(self.DATASET_DIR)

    #
    #   Override summary method
    #
    def summary(self):

        # Call superclass summary
        summary = super().summary()

        # Add unique fields
        summary['time_interval'] = self.time_interval

        return summary

    #
    # Gets data for a specified time interval from data source
    #
    def getDataForInterval(self, sample_start_time, sample_end_time, lookahead, input_length):
        pass

    def normalize_data(self, x, y):
        pass

    def parse_record(self, example):
        pass
