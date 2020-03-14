'''
TFUtils.py

Convinient utility functions for TensorFlow functionality that do not
belong in other objects due to the object oriented organization are 
found here.
'''

import tensorflow as tf
from tensorflow.python.platform import gfile

# Exports .pb file into tensorboard graphable logs
def extractTBfromGraph(model_filename, logDir=tblog.txt):

    # Start tf session
    with tf.Session() as sess:

        # Open model and get tb log file output
        with gfile.FastGFile(model_filename, 'rb') as f:
            graph_def = tf.GraphDef()
            graph_def.ParseFromString(f.read())
            g_in = tf.import_graph_def(graph_def)
            train_writer = tf.summary.FileWriter(logDir)
            train_writer.add_graph(sess.graph)
            train_writer.flush()
            train_writer.close()

            print("Now run: 'tensorboard --logdir [PATH-TO-LOG-FILE]")