import time
from Learning.Trainer import DNNTrainer
from Learning.DatasetHelper import DatasetHelper

# Define DNN trainer with dataset BTC for GDAX BTC-USD
trainer = DNNTrainer("BTC")

# Run trainer with x epochs and x hrs of data
trainer.train(100)

#currentTime = time.time()
#datasetHours = 372
#
#interval = [currentTime - (datasetHours * 3600), currentTime]
#timeRange = 120;
#lookahead = 10;
#
#
#datasetHelper = DatasetHelper("BTC2")
#datasetHelper.generateDataset("GDAX", "BTC-USD", interval, timeRange, lookahead)