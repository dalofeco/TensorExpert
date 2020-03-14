'''
TimeSeriesDataset.py by Dalofeco

An abstract time series dataset class that connects to create tf.data api datasets.

February 2019
'''

import tensorflow as tf
import numpy as np

from Datasets.Dataset import Dataset
from utils import Safe
from tqdm import tqdm
import logging
import datetime
import time


#
# General time series dataset abstract class
#
class TimeSeriesDataset(Dataset):

    # Append to expected details
    EXPECTED_ATTRIBUTES = Dataset.EXPECTED_ATTRIBUTES
    META_FIELDS = Dataset.META_FIELDS + ['time_interval', 'lookahead']
    META_GENERATE_FIELDS = Dataset.META_GENERATE_FIELDS + ['time_interval', 'lookahead']

    # Constructor
    def __init__(self, dataset_id, details=None):

        # Superclass constructor loads specified details
        super().__init__(dataset_id, details)

        # Define dataset directory
        self.DATASET_DIR = 'Datasets/Datasets/' + dataset_id + '/'

        # Create logger instance
        self.logger = logging.getLogger("TimeSeriesDataset-" + str(dataset_id))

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
    async def generate_dataset(self, details):

        # Make sure all necessary fields are provided
        if not Safe.keysInDict(details, self.EXPECTED_GENERATE_DETAILS):
            self.LOGGER.logError("Insufficient details to generate dataset!")
            return False

        # Unpack variables
        name = details['name']
        author = details['author']
        variables = details['variables']
        description = details['description']
        time_interval = details['time_interval']
        time_range = details['time_range']
        lookahead = details['lookahead']
        step_size = details['step_size']
        sets = details['sets']

        # try:

        # Define start time
        generate_start_time = time.time()

        # Calculate intervals for each set
        # Define input length as difference time range and lookahead overlap
        input_length = time_range - lookahead
        sample_count = {}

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

            self.logger.info("Processing {} set.".format(dataset_key))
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
                    sample = await self.get_data_for_interval(variables,
                                                              time_iterator,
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
                            features[var_name] = tf.train.Feature(int64_list=tf.train.Float64List(value=sample[var_name]))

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
                        self.logger.error("Invalid sample produced!")

                # Save set file names
                np.save(files_file_path, files)

            # Save count of samples
            sample_count[dataset_key] = count

        # All sets have been processed
        pass

        # Assume no samples
        train_samples = 0
        validation_samples = 0
        test_samples = 0
        holdout_samples = 0

        # Count samples for specified sets
        if train_key:
            train_samples = sample_count[train_key]
        if validation_key:
            validation_samples = sample_count[validation_key]
        if test_key:
            test_samples = sample_count[test_key]
        if holdout_key:
            holdout_samples = sample_count[holdout_key]

        # Calculate total num of samples
        total_samples = train_samples + validation_samples + test_samples + holdout_samples

        # Update all fields for dataset info summary
        self.details.update({
            'name': str(name),
            'author': str(author),
            'description': str(description),
            'date': int(details['date']),
            'size': int(input_length) * 8 * int(total_samples),
            'variables': variables,
            'sets': sets,
            'input_length': int(input_length),
            'total_samples': int(total_samples),
            'time_range': time_range,
            'time_interval': time_interval,
            'lookahead': lookahead,
        })

        # Calculate generation time
        time_elapsed = time.time() - generate_start_time
        hours = int(time_elapsed // 3600)
        minutes = int((time_elapsed - (hours * 3600)) // 60)
        seconds = int(time_elapsed - (hours * 3600) - (minutes * 60))

        # Log generation success
        self.LOGGER.log("---------------------------------------------------------------------")
        self.LOGGER.log(
            "---------- \"{0}\" dataset has been successfully generated! ----------".format(self.dataset_id))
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

        return True

    # except Exception as e:
    #     # Log the error
    #     self.LOGGER.logError(e)
    #
    #     # Delete the directory
    #     os.rmdir(self.DATASET_DIR)

    #
    # Gets data for a specified time interval from data source
    #
    async def get_data_for_interval(self, input_features, output_feature,
                                    start_time, end_time, lookahead, input_length):
        pass

    def normalize_data(self, x, y):
        pass

    def parse_record(self, example):
        pass
