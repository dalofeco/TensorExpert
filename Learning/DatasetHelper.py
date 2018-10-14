'''
DatasetHelper.py by Dalofeco

The DatasetHelper class connects to the MongoDB and reshapes 
the data to be usable in the training process.

March 2018
'''

import time
import numpy as np
import tensorflow as tf
from Databases.CryptoMongoHelper import CryptoMongoHelper

class DatasetHelper():

    # Constructor function defines database helper for
    # supplied exchange 
    #
    def __init__(self, exchange, currencyPair):
        
        # Set mongo helper for exchange and save currency pair 
        self.cryptoMongoHelper = CryptoMongoHelper(exchange)
        self.currencyPair = currencyPair
    
    
    # Generates the dataset by fetching from Mongo database
    # for the given time interval
    #
    #   Parameters:
    #       timeInterval: <[int, int]> - timestamps in seconds
    #   # Returns:
    #       dataset: {prices:[1,2], futurePrices:[3,4]}
    #
    def generateDataset(self, timeInterval):
        
        # Define time range for each batch
        TIME_RANGE = 3600 # 1 hour
        LOOKAHEAD = 600 # 10 minutes
        
        # Define validation split
        TEST_SPLIT = 0.2 # 20% of data for validation
        
        # Unpack start and end time
        startTime = timeInterval[0]
        endTime = timeInterval[1]
        
        # Get time range and find test and validation ranges
        timeRange =  endTime - startTime
        validationRange = timeRange * TEST_SPLIT
        testRange = timeRange - validationRange
        
        # Define start and end times for test dataset
        trainStartTime = startTime
        trainEndTime =  startTime + testRange
        
        # Define start and end times for validation dataset
        testStartTime = trainEndTime
        testEndTime = endTime
        
        
        # Define the training data generator function for tf.data dataset
        def trainDataGenerator():
            
            # Initialize currentTime to startTime
            currentTime = trainStartTime
            
            # Traverse the entire time range
            while currentTime < trainEndTime:
                
                # Define the interval
                interval = (currentTime, currentTime + TIME_RANGE)
                
                # Increase current time
                currentTime += TIME_RANGE

                # Get the price data
                data = self.cryptoMongoHelper.getIntervalPrices(self.currencyPair, interval)

                # Define prices and future prices arrays
                prices = []
                futurePrices = []

                # For each price item
                for i in range(0, len(data)-10):

                    # Get price and and next prices
                    prices.append(int(data[i]['price']))
                    futurePrices.append(int(data[i+10]['price']))
                    
                if (len(prices) == 50) and (len(futurePrices) == 50):       
                    yield [prices], [futurePrices]
           
        
        # Define the testing data generator function for tf.data dataset
        def testDataGenerator():
            
            # Initialize currentTime to startTime
            currentTime = testStartTime
            
            # Traverse the entire time range
            while currentTime < testEndTime:
                
                # Define the interval
                interval = (currentTime, currentTime + TIME_RANGE)
                
                # Increase current time
                currentTime += TIME_RANGE

                # Get the price data
                data = self.cryptoMongoHelper.getIntervalPrices(self.currencyPair, interval)

                # Define prices and future prices arrays
                prices = []
                futurePrices = []

                # For each price item
                for i in range(0, len(data)-10):

                    # Get price and and next prices
                    prices.append(int(data[i]['price']))
                    futurePrices.append(int(data[i+10]['price']))
                    
                if (len(prices) == 50) and (len(futurePrices) == 50):       
                    yield [prices], [futurePrices]
                
 
        # Define batch size 
        BATCH_SIZE = 2    
    
        # Define the dataset using data generator function
        train_dataset = tf.data.Dataset.from_generator(trainDataGenerator, output_types=(tf.int32, tf.int32)) # fetches    N x [ -- 2 x 50] tensor (N = num of data batches)
        test_dataset = tf.data.Dataset.from_generator(testDataGenerator, output_types=(tf.int32, tf.int32)) # fetches    N x [ -- 2 x 50] tensor (N = num of data batches)
        
        #dataset = dataset.batch(BATCH_SIZE) # convert to  N   [B x 2 x 50] tensor (B = batch size)
        # makes sure at least (X) fetches are readily availables
        
        train_dataset = train_dataset.prefetch(1) 
        test_dataset = test_dataset.prefetch(1) # makes sure at least (X) fetches are readily availables
        
        
        return train_dataset, test_dataset
    
        