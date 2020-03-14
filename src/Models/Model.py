'''
Model.py by Dalofeco

This file defines the base Model class, which generate TensorFlow
compatible models for easy training and evaluating.

'''

import abc
from utils.TEBaseClass import TEBaseClass


#
#   DNN Model Class for generating DNN models
#       for TensorFlow
#
class Model(TEBaseClass):

    EXPECTED_DETAILS = ["model_id", "author", "date"]
    EXPECTED_ATTRIBUTES = ["model_id"]
    EXPECTED_GENERATE_DETAILS = list(set(EXPECTED_DETAILS + EXPECTED_ATTRIBUTES))
    #
    # Constructor function
    #
    def __init__(self, model_id, details=None):

        # Call super constructor to load details
        super().__init__(details)

        # Save class variables
        self.model_id = model_id
        self.model = None
    
    #
    # Generates LSTM model and returns it
    #
    #   Parameters:
    #       shape: shape of input tensor
    #
    @abc.abstractmethod
    def generateModel(self):
        pass

