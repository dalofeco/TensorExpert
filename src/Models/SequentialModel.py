'''
DNNModel.py by Dalofeco

This file defines a DNNModel subclass, which generates TensorFlow
compatible models for easy training and evaluating.

'''

import tensorflow as tf
from tensorflow import keras

from Models.Model import Model
from Models.ModelTypes import LayerTypes, OptimizerAlgorithms, ActivationTypes
from utils.Logger import Logger

#
#   DNN Model Class for generating DNN models
#       for TensorFlow
#


class SequentialModel(Model):
    # Define expected class details
    EXPECTED_DETAILS = Model.EXPECTED_DETAILS + ["input_units", "output_units", "batch_size",
                                                 "learning_rate", "optimization_algorithm"]
    # Define expected class attributes
    EXPECTED_ATTRIBUTES = Model.EXPECTED_ATTRIBUTES + ["layers", "variables"]

    # Expected generate details are unique elements of attributes and details
    EXPECTED_GENERATE_DETAILS = list(
        set(EXPECTED_ATTRIBUTES + EXPECTED_DETAILS))

    # Define default activation function
    DEFAULT_ACTIVATION = ActivationTypes.RELU
    DEFAULT_RECURRENT_ACTIVATION = ActivationTypes.HARD_SIGMOID

    #
    # Constructor
    #
    def __init__(self, model_id, variables, layers, details):

        # Call superclass constructor to load details
        super().__init__(model_id, details)

        # Save new class variables
        self.layers = layers
        self.variables = variables

        # Define logger instance
        self.LOGGER = Logger("SequentialModel[{}]".format(model_id))

    #
    # Generates LSTM model and returns it
    #
    #   Parameters:
    #       shape: shape of input tensor
    #
    def generateModel(self):

        # Get relevant details
        input_units = self.metadata['input_units']
        output_units = self.metadata['output_units']
        batch_size = self.metadata['batch_size']
        learning_rate = self.metadata['learning_rate']
        optimization_algorithm = self.metadata['optimization_algorithm']

        # Define a keras sequential model with no layers
        model = keras.Sequential()

        # Add an InputLayer to with <input_length> to create placeholder
        model.add(keras.layers.InputLayer((input_units,),
                                          batch_size=batch_size,
                                          name="InputLayer"))

        # Iterate through user defined layers except the first and last
        for layer in self.layers:

            # Get node
            node = layer[0]

            # Number of nodes in layer shows multiplier
            multiplier = len(layer)

            # DENSE Layer
            if node['type'] == LayerTypes.DENSE:

                # Make sure allowed activation function is supplied in node
                if not node['activation'] in ActivationTypes.list:
                    raise Exception(
                        "Activation {} not supported.".format(node['activation']))

                # Define the activation function
                activation = node['activation'] or self.DEFAULT_ACTIVATION

                # Get optional L2 Regularization Rate
                regularization = None
                if 'l2_regularization' in node:
                    rate = float(node['l2_regularization'])
                    if not (0 < rate < 1):
                        rate = 0.5

                    regularization = tf.keras.regularizers.l2(rate)

                # Or L1 Regularization
                elif 'l1_regularization' in node:
                    rate = float(node['l1_regularization'])
                    if not (0 < rate < 1):
                        rate = 0.5
                    regularization = tf.keras.regularizers.l1(rate)

                # Add the Dense layer with options
                model.add(keras.layers.Dense(
                    int(input_units) * int(multiplier),
                    kernel_regularizer=regularization,
                    activation=activation))

            # LSTM Layer
            elif node['type'] == LayerTypes.LSTM:

                # Make sure allowed activation function is supplied in node
                if not node['activation'] in ActivationTypes.list:
                    raise Exception(
                        "Activation {} not supported.".format(node['activation']))

                # If specific recurrent activation specified
                if 'recurrent_activation' in node:
                    recurrent_activation = node['recurrent_activation']
                else:
                    recurrent_activation = self.DEFAULT_RECURRENT_ACTIVATION

                # Get optional L2 Regularization Rate
                regularization = None
                if 'l2_regularization' in node:
                    rate = float(node['l2_regularization'])
                    if not (0 < rate < 1):
                        rate = 0.5

                    regularization = tf.keras.regularizers.l2(rate)

                # Or L1 Regularization
                elif 'l1_regularization' in node:
                    rate = float(node['l1_regularization'])
                    if not (0 < rate < 1):
                        rate = 0.5
                    regularization = tf.keras.regularizers.l1(rate)

                # Add LSTM layer with options
                model.add(keras.layers.LSTM(int(input_units) * int(multiplier),
                                            activation=node['activation'],
                                            recurrent_activation=recurrent_activation,
                                            kernel_regularizer=regularization))

            # DROPOUT Layer
            elif node['type'] == LayerTypes.DROPOUT:

                # Make sure type and rate are specified
                if 'dropout_type' not in node or 'dropout_rate' not in node:
                    raise Exception("Specified dropout without type or rate.")

                # Get rate
                rate = float(node['dropout_rate'])
                if not (0 < rate < 1):
                    rate = 0.5

                if node['dropout_type'] == LayerTypes.DropoutLayerTypes.DROPOUT:
                    model.add(keras.layers.Dropout(rate))

                elif node['dropout_type'] == LayerTypes.DropoutLayerTypes.SPATIAL_DROPOUT_1D:
                    model.add(keras.layers.SpatialDropout1D(rate))

                elif node['dropout_type'] == LayerTypes.DropoutLayerTypes.SPATIAL_DROPOUT_2D:
                    model.add(keras.layers.SpatialDropout2D(rate))

                elif node['dropout_type'] == LayerTypes.DropoutLayerTypes.SPATIAL_DROPOUT_3D:
                    model.add(keras.layers.SpatialDropout3D(rate))

        # Add final output layer
        model.add(keras.layers.Dense(output_units, name="OutputDense"))

        # RMSProp optimizer
        if optimization_algorithm == OptimizerAlgorithms.RMS_PROP:
            optimizer = tf.optimizers.RMSprop(
                learning_rate=learning_rate)

        # Adam optimizer
        elif optimization_algorithm == OptimizerAlgorithms.ADAM:
            optimizer = tf.optimizers.Adam(
                learning_rate=learning_rate)

        # Gradient descent
        elif optimization_algorithm == OptimizerAlgorithms.GRADIENT_DESCENT:
            optimizer = tf.optimizers.SGD(
                learning_rate=learning_rate)

        # Default
        else:
            optimizer = tf.optimizers.RMSprop(
                learning_rate=learning_rate)

        # Compile model with options
        model.compile(
            loss='mse',
            optimizer=optimizer,
            metrics=['mse', 'acc', 'mean_absolute_error']
        )

        self.model = model
