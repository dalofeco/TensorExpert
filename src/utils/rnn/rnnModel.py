import math
import numpy as np
import pandas as pd

# Workaround for virtualenv ('Agg')
import matplotlib
matplotlib.use('Agg');
import matplotlib.pyplot as plt

#import tensorflow as tf
from keras.models import Sequential
from keras.layers import Dense
from keras.layers import LSTM
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error

# from tensorflow.contrib import learn
# from tensorflow.python.client import device_lib

# flags = tf.flags;
# loggin = tf.logging;

# flags.DEFINE_string("model", "small");
# flags.DEFINE_string("data_path", None);
# flags.DEFINE_string("model", "small", "A type of model. Possible options are: small, medium, large.")
# flags.DEFINE_string("data_path", None, "Where the training/test data is stored.")
# flags.DEFINE_string("save_path", None, "Model output directory.")
# flags.DEFINE_bool("use_fp16", False, "Train using 16-bit floats instead of 32bit floats")
# flags.DEFINE_integer("num_gpus", 1, "If larger than 1, Grappler AutoParallel optimizer "
#                      "will create multiple training replicas with each GPU "
#                      "running one replica.")
# flags.DEFINE_string("rnn_mode", None, "The low level implementation of lstm cell: one of CUDNN, "
#                     "BASIC, and BLOCK, representing cudnn_lstm, basic_lstm, "
#                     "and lstm_block_cell classes.")
# FLAGS = flags.FLAGS
# BASIC = "basic"
# CUDNN = "cudnn"
# BLOCK = "block"


# LOG_DIR = './ops_logs'
# TIMESTEPS = 10
# RNN_LAYERS = [{'steps': TIMESTEPS}]
# DENSE_LAYERS = [10, 10]
# TRAINING_STEPS = 100000
# BATCH_SIZE = 100
# PRINT_STEPS = TRAINING_STEPS / 100

# Define parameters for training
EPOCHS = 100;
BATCH_SIZE = 1;

# Define lookback 
look_back = 1;

# convert an array of values into a dataset matrix
def create_dataset(dataset, look_back=1):
  dataX, dataY = [], []
  for i in range(len(dataset) - look_back - 1):
    dataX.append([dataset[i][1]]);
    dataY.append([dataset[i+look_back][1]]);
  return np.array(dataX), np.array(dataY);

  # for i in range(len(dataset)-look_back-1):
  #   a = dataset[i:(i+look_back), 1]
  #   dataX.append(a)
  #   dataY.append(dataset[i + look_back, 0])
  # return np.array(dataX), np.array(dataY)

# Specify data set here
rawdata = pd.read_csv("../datasets/prices195.csv", engine='python', index_col=[0]);

# print(rawdata);

# Convert into numpy array
dataset = rawdata.values;
dataset = dataset.astype('float32');

# Initialize scalers for X and Y
scaler = MinMaxScaler(feature_range=(0, 1));

# Normalize the dataset to [0-1]
dataset = scaler.fit_transform(dataset);

# Define training and testing dataset size 
train_size = int(len(dataset) * 0.67);
test_size = len(dataset) - train_size;

# Split up dataset accordingly into startTrainer and test datasets
train,test = dataset[0:train_size,:], dataset[train_size:len(dataset),:]

# Define training and testing X and Y value arrays
trainX, trainY = create_dataset(train, look_back);
testX, testY = create_dataset(test, look_back);

# Reshape input to be [samples, time steps, features]
trainX = np.reshape(trainX, (trainX.shape[0], look_back, trainX.shape[1]));
testX = np.reshape(trainX, (trainX.shape[0], look_back, trainX.shape[1]));

# Create the LSTM model and fit it with training data
model = Sequential();
model.add(LSTM(4, input_shape=(BATCH_SIZE, look_back)));
model.add(Dense(1));
model.compile(loss='mean_squared_error', optimizer='adam');
model.fit(trainX, trainY, epochs=EPOCHS, batch_size=BATCH_SIZE, verbose=2);

# Make predictions
trainPredict = model.predict(trainX);
testPredict = model.predict(testX);

print(trainPredict);
print(testPredict);

# Combine results into same for as original input
trainData = np.array([trainY, trainPredict[0]]);
trainData = np.transpose(trainData);

# Invert results
trainData = scaler.inverse_transform(trainData);
trainPredict = trainData[:,1];
trainY = trainData[:0];

# Do the same for test 
testData = np.array([testY, testPredict]);
testData = np.transpose(testData);
testData = scaler.inverse_trainsform(testData);

testPredict = testData[:1];
testY = testData[:0];


# calculate root mean squared error
trainScore = math.sqrt(mean_squared_error(trainY[0], trainPredict[:,0]));
print('Train Score: %.2f RMSE' % (trainScore));
testScore = math.sqrt(mean_squared_error(testY[0], testPredict[:,0]));
print('Test Score: %.2f RMSE' % (testScore));


# shift startTrainer predictions for plotting
trainPredictPlot = np.empty_like(dataset)
trainPredictPlot[:, :] = np.nan
trainPredictPlot[look_back:len(trainPredict)+look_back, :] = trainPredict
# shift test predictions for plotting
testPredictPlot = np.empty_like(dataset)
testPredictPlot[:, :] = np.nan
testPredictPlot[len(trainPredict)+(look_back*2)+1:len(dataset)-1, :] = testPredict
# plot baseline and predictions
plt.plot(scaler.inverse_transform(dataset))
plt.plot(trainPredictPlot)
plt.plot(testPredictPlot)
plt.show()



# print(len(startTrainer), len(test));

# X, y = load_csvdata(rawdata, TIMESTEPS, seperate=False)


# regressor = learn.TensorFlowEstimator(model_fn=lstm_model(TIMESTEPS, RNN_LAYERS, DENSE_LAYERS), 
#                                       n_classes=0,
#                                       verbose=1,  
#                                       steps=TRAINING_STEPS, 
#                                       optimizer='Adagrad',
#                                       learning_rate=0.03, 
#                                       batch_size=BATCH_SIZE)




# validation_monitor = learn.monitors.ValidationMonitor(X['val'], y['val'],
#                                                       every_n_steps=PRINT_STEPS,
#                                                       early_stopping_rounds=1000)

# regressor.fit(X['startTrainer'], y['startTrainer'], monitors=[validation_monitor], logdir=LOG_DIR)


# predicted = regressor.predict(X['test'])
# mse = mean_absolute_error(y['test'], predicted)
# print ("Error: %f" % mse)

# plot_predicted, = plt.plot(predicted, label='predicted')
# plot_test, = plt.plot(y['test'], label='test')
# plt.legend(handles=[plot_predicted, plot_test])