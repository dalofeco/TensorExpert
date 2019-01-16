'''
DatasetHelper.py by Dalofeco

The DatasetHelper class connects to the MongoDB and reshapes 
the data to be usable in the training process.

March 2018
'''

import time, os
import numpy as np
import tensorflow as tf
from Constants.Exchanges import Exchanges
from Databases.CryptoMongoHelper import CryptoMongoHelper
from utils.Logger import Logger
from utils import Safe
from tqdm import tqdm

#
## Dataset Helper class for building dataset and providing
#   tf.data.Dataset datasets for use in training and testing
#
class DatasetHelper():

    # Constructor function defines database helper for
    # supplied exchange 
    #
    #   Parameters:
    #       name: <string> - dataset name to use (in Datasets folder)
    #
    def __init__(self, name):
        
        # Define a logger
        self.LOGGER = Logger("DatasetHelper")
        
        # Save name
        self.NAME = name
        
        # Define datasets base path
        self.BASE_PATH = os.getcwd() + "/Learning/Datasets/"
        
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
    
    
    #   
    # Fetch and generate the dataset from MongoDB server
    #   and save locally for easy usage in training
    #
    #   Parameters:
    #       time_interval: <[int, int]> - timestamps in seconds for entire dataset
    #       time_range: <int>  -  minutes (x) to include in each sample
    #       lookahead: <int> - minutes for future (y) lookahead (x + lookahead = y)
    #       validation_split: <float> - fraction of dataset used for testing (default of 0.2)
    #
    def generateDataset(self, exchange, currency_pair, time_interval, time_range, lookahead, validation_split=0.2):
        
        # If exchange is not supported
        if exchange not in Exchanges.keys():
            self.LOGGER.log("Exchange not supported")
            raise Exception("Exchange not supported")
            
        # Make sure currency pair is supported
        if currency_pair not in Exchanges[exchange]['currencyPairs']:
            self.LOGGER.log("Currency pair not supported")
            raise Exception("Currency pair not supported")
            
        
        
        self.LOGGER.log("Starting dataset generation...")
        generate_start_time = time.time()
        
        # Generate new dataset directories (may raise exception if unable to create, but needed dirs)
        self.generateDirectories()
        
        
        # Define mongo helper for exchange and save currency pair 
        cryptoMongoHelper = CryptoMongoHelper(exchange)
        
        
        # Define input length as difference time range and lookahead overlap
        input_length = time_range - lookahead
        
        # Unpack start and end time
        start_time = time_interval[0]
        end_time = time_interval[1]
        data_time_range = end_time - start_time
        
        # Calculate training set start and end times
        train_start_time = start_time
        train_end_time = start_time + (data_time_range * (1-validation_split))
        
        # Define testing set start and end times
        validation_start_time = train_end_time
        validation_end_time = end_time
        
        
        # One for training, one for testing
        for i in range(0,2):
            
            # Initialize empty files array
            files = []
        
            # Training Options
            if i == 0:
                self.LOGGER.log("Processing Training Dataset")
                current_time = train_start_time
                specified_end_time = train_end_time
                record_file_path = self.TRAINING_DIR + "{}.tfrecord"
                files_file_path = self.DATASET_DIR + "train.npy"
                counter = 0
            
            # Validation Options
            else:
                self.LOGGER.log("Processing Validation Dataset")
                current_time = validation_start_time
                specified_end_time = validation_end_time
                record_file_path = self.VALIDATION_DIR + "{}.tfrecord"
                files_file_path = self.DATASET_DIR + "validation.npy"
                counter = 0


            # Traverse the training time range with tqdm progress bar
            for current_time in tqdm(range(int(current_time), int(specified_end_time), int(time_range * 60))):

                # Define the interval
                interval = (current_time, current_time + (time_range * 60))

                # Get the price data
                data = cryptoMongoHelper.getIntervalPrices(currency_pair, interval)

                # Define prices and future prices sample arrays
                prices_sample = []
                future_sample = []            

                # For each price item
                for i in range(0, (len(data)-lookahead)):

                    # Get price and and next prices
                    prices_sample.append(int(data[i]['price']))
                    future_sample.append(int(data[i+10]['price']))

                # If the length is of expected length, add to dataset
                if (len(prices_sample) == input_length) and (len(future_sample) == input_length):  

                    # Convert to feature for tfrecord format
                    price_feature = tf.train.Feature(int64_list=tf.train.Int64List(value=prices_sample))
                    future_feature = tf.train.Feature(int64_list=tf.train.Int64List(value=future_sample))

                    # Define example protobuf with features
                    example = tf.train.Example(features=tf.train.Features(feature={
                        'price': price_feature,
                        'future': future_feature
                    }))
                    
                    # Generate filename for this record
                    record_file_name = record_file_path.format(counter)

                    # Open tfrecord writer and write tf record to file
                    with tf.python_io.TFRecordWriter(record_file_name) as writer:
                        writer.write(example.SerializeToString())
                    
                    
                    # Save relative file path to appropriate set
                    files.append(record_file_name)

                    # Increment counter
                    counter += 1
                
                # Save train file names 
                np.save(files_file_path, files) 
                
                
        # Calculate generation time
        time_elapsed = time.time() - generate_start_time
        hours = int(time_elapsed // 3600)
        mins = int((time_elapsed - (hours * 3600)) // 60)
        seconds = int(time_elapsed - (hours * 3600) - (mins * 60))
        
        # Calculate num of samples
        train_samples = (counter / 2) * 10
        validation_samples = counter
                
        # Log generation success
        self.LOGGER.log("---------------------------------------------------------------------", True)
        self.LOGGER.log("---------- \"{0}\" dataset has been successfully generated! -----------".format(self.NAME), True)
        self.LOGGER.log("------------------------ Time Elapsed: {0:02d}:{1:02d}:{2:02d} ------------------------".format(hours, mins, seconds), True)
        self.LOGGER.log("---------------------------------------------------------------------", True)
        self.LOGGER.log("----- Train Set: {0:02d}% ------------------ Validation Set: {1:02d}% -----".format(int((1-validation_split)*100), int(validation_split*100), True))
        self.LOGGER.log("------- Samples: {0} ------------------------------- Samples: {1} -------".format(train_samples, validation_samples), True)      
        self.LOGGER.log("-------------------------- Input Length: {0} ------------------------------".format(input_length), True)
        self.LOGGER.log("---------------------------------------------------------------------", True)


        return input_length
        
    
    
    #
    # Load dataset from generated dataset files onto tf.data.Datasets for training and validation
    #
    #   Parameters:
    #       batch_size: <int> - size of batches to group samples into
    #       shuffle: <boolean> - option for shuffling datasets
    #
    def loadDataset(self, batch_size=16, shuffle=True):
        
        # Define prefetch
        PREFETCH = 20
        
        # Parsing record function for datasets
        def _parse_record(example_protobuf):
            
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
            
                    
        # Load filename records for train and validation sets
        train_records = np.load(self.DATASET_DIR + "train.npy")
        validation_records = np.load(self.DATASET_DIR + "validation.npy")
    
        # Define the datasets using data generator function
        train_dataset = tf.data.TFRecordDataset(train_records)              # fetches    N x [    2 x LEN] tensor (N = num of data samples)
        validation_dataset = tf.data.TFRecordDataset(validation_records)    # fetches    N x [    2 x LEN] tensor (N = num of data samples)
        
        # Parse the records using parse functions
        train_dataset = train_dataset.map(_parse_record)
        validation_dataset = validation_dataset.map(_parse_record)
        
        # Batch elements 
        train_dataset = train_dataset.batch(batch_size)                     # convert to N x [B x 2 x LEN] tensor (B = batch size) (N = data samples / B)
        validation_dataset = validation_dataset.batch(batch_size)
        
        # Shuffle datasets if specified
        if (shuffle):
            train_dataset = train_dataset.shuffle(buffer_size=len(train_records) + 10)
            validation_dataset = validation_dataset.shuffle(buffer_size=len(validation_records) + 10)
        
        # Makes sure at least (X) fetches are readily availables
        train_dataset = train_dataset.prefetch(PREFETCH) 
        validation_dataset = validation_dataset.prefetch(PREFETCH) # makes sure at least (X) fetches are readily availables
        
        
        return train_dataset, validation_dataset
    
        