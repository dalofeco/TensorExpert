'''
LSTM.py by Dalofeco

This file defines the generateLSTM function, which generates an LSTM
TensorFlow graph ready for training with pre-defined parameters.

March 2018
'''

def generateLSTM(series_length, input_length):
    
    # Define training parameters
    input_length = 1
    lookback = 16
    num_epochs = 4
    total_series_length = series_length
    truncated_backprop_length = 16
    state_size = 2048
    echo_step = 3
    batch_size = 8
    num_batches = total_series_length//batch_size//truncated_backprop_length
    
    # Define placeholders for X and Y batches
    X_batch_ph = tf.placeholder(tf.float32, [batch_size, truncated_backprop_length, 1])
    y_batch_ph = tf.placeholder(tf.float32, [batch_size, 1])