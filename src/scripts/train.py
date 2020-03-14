from Trainer.Trainer import DNNTrainer

# Define DNN trainer with dataset BTC for GDAX BTC-USD
trainer = DNNTrainer("BTC")

# Run trainer with x epochs and x hrs of data
trainer.startTrainer(10000)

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