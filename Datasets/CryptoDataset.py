"""
Dataset.py by Dalofeco

The DatasetHelper class connects to the InfluxDB and reshapes
the data to be usable in the training process.

August 2019
"""
import abc
import json
import logging
import time

import numpy as np
import tensorflow as tf
from pathlib import Path

from tqdm import tqdm

from Constants.Exceptions import InsufficientMetadataException, InvalidMetricException
from Databases.InfluxDB.CryptoInfluxDBHelper import CryptoInfluxDBHelper
from utils import Safe


#
# Dataset class for building dataset and providing
#   tf.data.Dataset datasets for use in training and testing
#
class CryptoDataset:

    # Define acceptable keys for dataset sets
    TRAINING_KEYS = ['train', 'training']
    VALIDATION_KEYS = ['validation', 'dev']
    TEST_KEYS = ['test']
    HOLDOUT_KEYS = ['holdout']

    FEATURE_NAMES = ['price', 'volume_24h', 'best_ask', 'best_bid']

    # Define a logger
    logger = logging.getLogger(__name__)

    # Constructor function defines database helper for
    # supplied exchange 
    #
    #   Parameters:
    #       id: <string> - dataset id to use (in Datasets folder)
    #
    def __init__(self, dataset_id):

        # Save dataset id and author
        self.dataset_id = dataset_id

        # Save dataset dir based on id
        self.dataset_path = Path('Datasets/Datasets/' + self.dataset_id + '/')
        meta_path = self.dataset_path / 'meta.json'

        # Initialize metadata attr to None
        self.meta = Meta.load(meta_path)
        if not self.meta.is_complete():
            raise InsufficientMetadataException("Incomplete metadata loaded into Dataset!")

    #
    # Fetch and generate the dataset from MongoDB server
    #   and save locally for easy usage in training
    #
    #   Parameters:
    #       dataset_id:         <string>        - unique id for dataset
    #       name:               <string>        - name for the dataset
    #       input_variable:     <[string]>      - input variable names in list
    #       output_variable:    <string>        - output variable name
    #       time_interval:      <[int, int]>    - timestamps in seconds for entire dataset
    #       time_range:         <int>           - minutes (x) to include in each sample
    #       lookahead:          <int>           - minutes for future (y) lookahead (x + lookahead = y)
    #       sets:               {<float>}       - dict fraction of dataset used for train/test/dev sets
    #       exchange:           <string>        - exchange to fetch data from
    #       currency_pair:      <string>        - currency pair to examine
    #             {
    #                 'training': 80,
    #                 'testing': 15,
    #                 'validation': 5,
    #                 'holdout': 0,
    #             }
    #
    @classmethod
    async def generate_dataset(cls, generate_metadata):

        # Make sure all necessary fields are provided
        if not Safe.keysInDict(generate_metadata, Meta.META_GENERATE_FIELDS):
            raise InsufficientMetadataException("Insufficient metadata to generate dataset!")

        # Define metadata
        meta = Meta(generate_metadata)

        # Define start time
        generate_start_time = time.time()

        # Define input length as difference time range and lookahead overlap
        meta.input_length = meta.time_range - meta.lookahead
        sample_count = {}

        # Unpack start and end time
        start_time = int(meta.time_interval[0])
        end_time = int(meta.time_interval[1])
        data_time_range = end_time - start_time

        # Get keys for each set
        train_key = Safe.whichKeyInDict(meta.sets, cls.TRAINING_KEYS)
        test_key = Safe.whichKeyInDict(meta.sets, cls.TEST_KEYS)
        validation_key = Safe.whichKeyInDict(meta.sets, cls.VALIDATION_KEYS)
        holdout_key = Safe.whichKeyInDict(meta.sets, cls.HOLDOUT_KEYS)

        # Define current time as iterator
        current_time = start_time

        # Define dict to store record files
        record_files = {}

        # For each set
        for set_key in meta.sets:

            cls.logger.info("Processing {} set...".format(set_key))
            count = 0

            # Make sure not 0% split
            if meta.sets[set_key] != 0:

                # Create files list
                set_record_files = []

                # Convert split percentage to decimal
                set_split = meta.sets[set_key] / 100

                # Calculate set start and end times
                set_start_time = current_time
                set_end_time = set_start_time + (set_split * data_time_range)
                current_time = set_end_time

                # Traverse the training time range with tqdm progress bar with lookahead steps
                for time_iterator in tqdm(range(int(set_start_time), int(set_end_time), int(meta.step_size * 60))):

                    # Fetch a sample for specified interval
                    sample = await cls.get_data_for_interval(meta.input_variables, meta.output_variable,
                                                             meta.exchange, meta.currency_pair,
                                                             time_iterator,
                                                             time_iterator + ((meta.time_range + meta.lookahead) * 60),
                                                             meta.lookahead,
                                                             meta.input_length)

                    # Make sure sample is valid
                    if not sample:

                        # Sample is not valid
                        cls.logger.error("Invalid sample produced!")
                        continue

                    # Increment the count
                    count += 1

                    # Define empty features dict for example protobuf
                    features = {}

                    # Iterate through each variable name
                    for var_name in meta.input_variables:

                        # Convert to feature for tfrecord format and add to dict
                        features[var_name] = tf.train.Feature(
                                float_list=tf.train.FloatList(value=sample[var_name]))

                    # Define example protobuf with features
                    example_proto = tf.train.Example(features=tf.train.Features(feature=features))

                    # Generate filename for this record
                    record_file_name = "{}-{}".format(meta.dataset_id, count)

                    # Open TFRecordWriter and write tf record to file
                    with tf.io.TFRecordWriter(record_file_name) as writer:
                        writer.write(example_proto.SerializeToString())

                    # Save file name to appropriate set
                    set_record_files.append(record_file_name)

                # Save set file names
                record_files[set_key] = set_record_files

            # Save count of samples
            sample_count[set_key] = count

        # All sets have been processed
        meta.records = record_files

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
        meta.total_samples = train_samples + validation_samples + test_samples + holdout_samples

        # Calculate mean and std dev for normalization
        meta.stats = await cls.get_stats_for_interval(meta.input_variables, meta.output_variable,
                                                      meta.exchange, meta.currency_pair,
                                                      start_time, end_time)

        # Calculate generation time
        time_elapsed = time.time() - generate_start_time
        hours = int(time_elapsed // 3600)
        minutes = int((time_elapsed - (hours * 3600)) // 60)
        seconds = int(time_elapsed - (hours * 3600) - (minutes * 60))

        # Log generation success
        cls.logger.info("---------------------------------------------------------------------")
        cls.logger.info(
            "---------- \"{0}\" dataset has been successfully generated! ----------".format(meta.dataset_id))
        cls.logger.info(
            "------------------------ Time Elapsed: {0:02d}:{1:02d}:{2:02d} ------------------------".format(hours,
                                                                                                             minutes,
                                                                                                             seconds))
        cls.logger.info("---------------------------------------------------------------------")
        cls.logger.info("----- Train Set: {0:02d}% ------------------ Validation Set: {1:02d}% -----".format(
            int(train_samples / meta.total_samples * 100), int(validation_samples / meta.total_samples * 100)))
        cls.logger.info("---- Train Samples: {0:02d} --------------- Validation Samples: {1:02d} ---------".format(
            int(train_samples), int(validation_samples)))
        cls.logger.info("----- Test Set: {0:02d}% -------------------- Holdout Set: {1:02d}% -------".format(
            int(test_samples / meta.total_samples * 100), int(holdout_samples / meta.total_samples * 100)))
        cls.logger.info("---- Test Samples: {0:02d} ----------------- Holdout Samples: {1:02d} -----".format(
            int(test_samples), int(holdout_samples)))
        cls.logger.info(
            "---------------------------------------- Total Samples {0:d} ---------------".format(meta.total_samples))
        cls.logger.info(
            "---------------------------------------- Input Length: {0} -----------------".format(meta.input_length))
        cls.logger.info("---------------------------------------------------------------------")

        return True

    #
    # Loads the dataset as tf.data input pipeline
    #
    def load_dataset(self, batch_size=16, prefetch=32, shuffle=True):

        # Define empty dict
        data_sets = {}

        # Unpack necessary metadata
        records = self.meta.records
        sets = self.meta.sets

        # Check out all sets
        for set_name in sets:

            # Make sure set is not 0%
            if sets[set_name] != 0:

                # Load record paths from numpy file
                set_records = records[set_name]

                # Define the dataset using data generator function
                dataset = tf.data.TFRecordDataset(set_records)

                # Parse the records using parse functions
                dataset = dataset.map(self.parse_record)

                # Normalize elements
                dataset = dataset.map(self.normalize_data)

                # Batch elements
                dataset = dataset.batch(batch_size, drop_remainder=True)

                # Shuffle dataset if specified
                if shuffle:
                    dataset = dataset.shuffle(buffer_size=int(len(set_records) / batch_size))

                # Makes sure at least (X) fetches are readily available
                dataset = dataset.prefetch(prefetch)

                # Calculate the length of the dataset
                length = int(np.floor([len(set_records) / batch_size])[0])

                data_sets[set_name] = (dataset, length)

        return data_sets

    #
    # Gets data for a specified time interval from data source
    #
    @classmethod
    async def get_data_for_interval(cls, input_features, output_feature, exchange, currency_pair,
                                    start_time, end_time, lookahead, input_length):

        # Make sure feature is valid
        for feature in input_features:
            if feature not in cls.FEATURE_NAMES:
                raise InvalidMetricException("Input feature is not available: {}".format(feature))

        if output_feature not in cls.FEATURE_NAMES:
            raise InvalidMetricException("Output feature is not available: {}".format(output_feature))

        # Define samples to return None in case of error
        samples = None

        # Define a cryptoMongoHelper to access data
        influxdb_helper = CryptoInfluxDBHelper(exchange)

        # Define the interval
        interval = (start_time, end_time)

        # Define aggregation seconds
        aggregation = 5

        all_features = input_features
        if output_feature not in all_features:
            all_features.append(output_feature)

        # Get the price data
        data = await influxdb_helper.get_interval_values(
            all_features, currency_pair, interval, aggregation
        )

        # Make sure sufficient data provided to avoid out of index
        if len(data) >= input_length + lookahead:

            # Initialize samples dict
            samples = {}
            for feature in all_features:
                samples[feature] = []
            samples['output'] = []

            # For each data item
            for ii in range(0, input_length):

                # For each metric
                for feature in input_features:
                    samples[feature].append(float(data[ii][feature]))

                # Future output sample
                samples['output'].append(float(data[ii + lookahead][output_feature]))

        # Insufficient data
        else:
            cls.logger.error("Insufficient data ({}) for defined input length of {}"
                             .format(len(data), input_length))

        return samples

    #
    # Gets data for a specified time interval from data source
    #
    @classmethod
    async def get_stats_for_interval(cls, input_features, output_feature, exchange, currency_pair,
                                     start_time, end_time):

        # Make sure feature is valid
        for feature in input_features:
            if feature not in cls.FEATURE_NAMES:
                raise InvalidMetricException("Input feature is not available: {}".format(feature))

        if output_feature not in cls.FEATURE_NAMES:
            raise InvalidMetricException("Output feature is not available: {}".format(output_feature))

        # Define a cryptoMongoHelper to access data
        influxdb_helper = CryptoInfluxDBHelper(exchange)

        # Define the interval
        interval = (start_time, end_time)

        all_features = input_features
        all_features.append(output_feature)

        # Get the price data
        means = await influxdb_helper.get_interval_mean(
            all_features, currency_pair, interval
        )

        std_devs = await influxdb_helper.get_interval_std_dev(
            all_features, currency_pair, interval
        )

        # Define stats dict
        stats = {}

        # Get mean and std dev in one dict for each feature
        for feature in all_features:
            stats[feature] = {
                'mean': means[feature],
                'std_dev': std_devs[feature]
            }

        return stats

    # Parsing record function for datasets used by Trainer for decoding .tfrecords
    #
    #
    def parse_record(self, example_protobuf):

        features_schema = {}

        # Define schema for input features
        for input_variable in self.meta.input_variables:
            features_schema[input_variable] = tf.io.FixedLenFeature([], tf.float32, default_value=0.0)

        # Define the schema of output feature
        features_schema["output"]: tf.io.FixedLenFeature([], tf.float32, default_value=0.0)

        # Parse features from protobuf using schema
        parsed_features = tf.io.parse_example(example_protobuf, features_schema)

        return parsed_features

    # Preprocess and normalize data
    def normalize_data(self, price, future):
        # current_range = [[0, 20000]]
        # normed_range = [[0, 1]]
        #
        # current_min, current_max = tf.expand_dims(current_range[:, 0], 1), tf.expand_dims(current_range[:, 1], 1)
        # normed_min, normed_max = tf.expand_dims(normed_range[:, 0], 1), tf.expand_dims(normed_range[:, 1], 1)
        # x_normed = (x - current_min) / (current_max - current_min)
        # x_normed = x_normed * (normed_max - normed_min) + normed_min
        # y_normed = (y - current_min) / (current_max - current_min)
        # y_normed = y_normed * (normed_max - normed_min) + normed_min

        return price / 20000, future / 20000


class Meta:
    """
    The Meta class defines metadata attributes for a dataset

    """

    DATASETS_BASE_PATH = Path("Datasets/Datasets")

    # Define expected details for datasets (extend these if adding variables)
    META_FIELDS = [
        "dataset_id", "name", "time_interval", "time_range", "lookahead", "step_size",
        "input_variables", "output_variable", "sets",
        "create_time", "size", "input_length", "total_samples", "records",
        "exchange", "currency_pair"
    ]

    # Define meta values needed for dataset generation
    META_GENERATE_FIELDS = [
        "dataset_id", "name", "time_interval", "time_range", "lookahead", "step_size", "input_variables",
        "output_variable", "sets",
        "exchange", "currency_pair",
    ]

    # Required values for generation
    dataset_id = None
    name = None
    time_interval = None
    time_range = None
    lookahead = None
    step_size = None
    input_variables = []
    output_variable = []
    sets = None

    # Automatically set values after generation
    create_time = None
    size = None
    input_length = None
    total_samples = None
    records = None
    stats = {}

    # Custom values for CryptoDataset
    exchange = None
    currency_pair = None

    # Constructor
    def __init__(self, metadata=None):
        if metadata:
            for meta_key in self.META_FIELDS:
                if meta_key in metadata:
                    setattr(self, meta_key, metadata[meta_key])

        # Make sure all details provided
        # if not Safe.keysInDict(metadata, self.META_FIELDS):
        #     raise InsufficientMetadataException("Database metadata incomplete!")

        # Unpack meta variables
        # self.dataset_id = metadata['dataset_id']
        # self.name = metadata['name']
        # self.input_variables = metadata['input_variables']
        # self.output_variable = metadata['output_variable']
        # self.time_interval = metadata['time_interval']
        # self.time_range = metadata['time_range']
        # self.lookahead = metadata['lookahead']
        # self.step_size = metadata['step_size']
        # self.sets = metadata['sets']
        # self.create_time = metadata['create_time']
        # self.size = metadata['size']
        # self.input_length = metadata['input_length']
        # self.total_samples = metadata['total_samples']
        # self.records = metadata['records']

    def is_complete(self):
        for meta_key in self.META_FIELDS:
            if not self[meta_key]:
                return False
        return True

    #
    # Loads the dataset metadata
    #
    @classmethod
    def load(cls, meta_path):

        # Make sure meta file exists
        if not meta_path.is_file():
            raise FileNotFoundError("Metadata file not found.")

        # Load from file and parse as json
        metadata = json.loads(meta_path.read_text())

        # Make sure all expected metadata is there
        if not Safe.keysInDict(metadata, cls.META_FIELDS):
            raise InsufficientMetadataException("Loaded metadata does not contain all expected fields!")

        # Return new metadata object
        return cls(metadata)

    #
    # Saves the dataset metadata
    #
    def save(self):

        metadata = {}

        # For each metadata field
        for meta_key in self.META_FIELDS:

            # Make sure all metadata values are supplied
            if not self[meta_key]:
                raise InsufficientMetadataException("Metadata not specified!")

            # Export to dict
            metadata[meta_key] = self[meta_key]

        # Use class function to save dict
        self.save_metadata(metadata)

    @classmethod
    def save_metadata(cls, metadata):

        # Make sure all expected details are present
        if not Safe.keysInDict(metadata, cls.META_FIELDS):
            raise InsufficientMetadataException("Missing meta fields for save_meta()")

        # Define meta path
        meta_path = cls.DATASETS_BASE_PATH / metadata['dataset_id'] / "meta.json"

        # Save to dataset path as json
        meta_path.write_text(json.dumps(metadata))

    #
    # Define getitem inner method for [] access
    #
    def __getitem__(self, item):
        return getattr(self, item)