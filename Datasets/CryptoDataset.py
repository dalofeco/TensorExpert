'''
CryptoDataset.py by Dalofeco

A specific dataset class that connects to the MongoDB crypto prices
to generate datasets and create tf.data api datasets.

February 2019
'''

import tensorflow as tf

from Databases.MongoDB.CryptoMongoHelper import CryptoMongoHelper
from Datasets.TimeSeriesDataset import TimeSeriesDataset
from utils.Logger import Logger


#
# Specific to MongoDB crypto databases
#
class CryptoDataset(TimeSeriesDataset):

    # Append to expected details
    EXPECTED_ATTRIBUTES = TimeSeriesDataset.EXPECTED_ATTRIBUTES
    EXPECTED_DETAILS = TimeSeriesDataset.EXPECTED_DETAILS + ['exchange', 'currency_pair']
    EXPECTED_GENERATE_DETAILS = TimeSeriesDataset.EXPECTED_GENERATE_DETAILS + ['exchange', 'currency_pair']

    # Constructor
    def __init__(self, dataset_id, details):

        # Superclass constructor
        super().__init__(dataset_id, details)

        # Define a logger for specific dataset
        self.LOGGER = Logger("CryptoDataset-" + str(dataset_id))

        # Set the specific type of dataset
        self.details['type'] = "CryptoDataset"

    #
    # Gets data for a specified time interval from data source
    #
    async def getDataForInterval(self, sample_start_time, sample_end_time, lookahead, input_length):

        # Define samples to return None in case of error
        samples = None

        # Define a cryptoMongoHelper to access data
        cryptoMongoHelper = CryptoMongoHelper(self.details['exchange'])

        # Define the interval
        interval = (sample_start_time, sample_end_time)

        # Get the price data
        data = await cryptoMongoHelper.getIntervalPrices(self.details['currency_pair'], interval)

        # Define prices and future prices sample arrays
        prices_sample = []
        future_sample = []

        # Make sure sufficient data provided to avoid
        if len(data) >= input_length + lookahead:

            # For each price item
            for ii in range(0, input_length):
                # Get price and and next prices
                prices_sample.append(int(data[ii]['price']))
                future_sample.append(int(data[ii + lookahead]['price']))

            # If the length is of expected length, add to dataset
            if (len(prices_sample) == input_length) and (len(future_sample) == input_length):

                # Add entry to dataset
                samples = {'price': prices_sample, 'future': future_sample}

            # Improper lengths
            else:
                self.LOGGER.logError("Improper sample lengths in getDatForInterval()")

        # Insufficient data
        else:
            self.LOGGER.logError(
                "Insufficient data ({}) for defined input length of {}".format(len(data), input_length))

        return samples

    # Parsing record function for datasets
    def parse_record(self, example_protobuf):

        # Define the schema of features
        features_schema = {
            "price": tf.VarLenFeature(tf.int64),
            "future": tf.VarLenFeature(tf.int64),
        }

        # Parse features from protobuf using schema
        parsed_features = tf.parse_single_example(example_protobuf, features_schema)

        # Convert to dense tensors
        price_tensor = tf.sparse_tensor_to_dense(parsed_features['price'])
        future_tensor = tf.sparse_tensor_to_dense(parsed_features['future'])

        return price_tensor, future_tensor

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
