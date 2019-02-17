'''
DNNModel.py by Dalofeco

This file defines a DNNModel subclass, which generates TensorFlow
compatible models for easy training and evaluating.

'''

import tensorflow as tf
from tensorflow import keras

from Models.Model import Model;
from utils.Logger import Logger


#
#   DNN Model Class for generating DNN models
#       for TensorFlow
#
class SequentialModel(Model):
    # Define expected details for generation
    EXPECTED_GENERATE_DETAILS = ["model_id", "author", "variables", "layers", "input_units", "output_units"]

    #
    # Constructor
    #
    def __init__(self, model_id, author, layers, variables, input_units, output_units):

        # Call superclass constructor
        super().__init__(model_id, author)

        # Save class variables
        self.layers = layers
        self.variables = variables
        self.input_units = int(input_units)
        self.output_units = int(output_units)

        # Define logger class
        self.LOGGER = Logger("SequentialModel")

    #
    # Exports values to dict
    #
    def export(self):

        return {
            'model_id': self.model_id,
            'author': self.author,
            'variables': self.variables,
            'layers': self.layers,
            'input_units': self.input_units,
            'output_units': self.output_units,
        }

    #
    # Generates LSTM model and returns it
    #
    #   Parameters:
    #       shape: shape of input tensor
    #
    def generateModel(self):

        # Define default activation function
        default_activation = 'relu'

        # Define a keras sequential model with no layers
        model = keras.Sequential()

        # Add an InputLayer to with <input_length> to create placeholder
        model.add(keras.layers.InputLayer((self.input_units-10,),
                                          batch_size=16,
                                          name="InputLayer"))

        # Iterate through user defined layers except the first and last
        for layer in self.layers:

            # Get node
            node = layer[0]

            # Number of nodes in layer shows multiplier
            multiplier = len(layer)

            # DENSE Layer
            if node['type'] == 'DENSE':

                # Define the activation function
                activation = str(node['activation']).lower() or default_activation

                # Get optional L2 Regularization Rate
                regularization = None
                if 'l2_regularization' in node:
                    rate = node['l2_regularization']
                    if not (0 < rate < 1):
                        rate = 0.5

                    regularization = tf.keras.regularizers.l2(rate)

                # Or L1 Regularization
                elif 'l1_regularization' in node:
                    rate = node['l1_regularization']
                    if not (0 < rate < 1):
                        rate = 0.5
                    regularization = tf.keras.regularizers.l1(rate)

                # Add the Dense layer with options
                model.add(keras.layers.Dense(
                    self.input_units * multiplier,
                    kernel_regularizer=regularization,
                    activation=activation))

            # DROPOUT Layer
            elif node['type'] == 'DROPOUT':

                if 'dropout_type' not in node or 'dropout_rate' not in node:
                    raise Exception("Specified dropout without type or rate.")

                # Get rate
                rate = float(node['dropout_rate'])
                if not (0 < rate < 1):
                    rate = 0.5

                if node['dropout_type'] == 'DROPOUT':
                    model.add(keras.layers.Dropout(rate))

                elif node['dropout_type'] == 'SPATIAL_DROPOUT_1D':
                    model.add(keras.layers.SpatialDropout1D(rate))

                elif node['dropout_type'] == 'SPATIAL_DROPOUT_2D':
                    model.add(keras.layers.SpatialDropout2D(rate))

                elif node['dropout_type'] == 'SPATIAL_DROPOUT_3D':
                    model.add(keras.layers.SpatialDropout3D(rate))

        # Add final output layer
        model.add(keras.layers.Dense(self.output_units-10, name="OutputDense"))

        # Define optimizer function
        optimizer = tf.train.RMSPropOptimizer(learning_rate=0.0001)

        # Compile model with options
        model.compile(
            loss='mse',
            optimizer=optimizer,
            metrics=['mse', 'acc', 'mean_absolute_error']
        )

        self.model = model
