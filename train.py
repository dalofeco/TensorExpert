from Learning.Trainer import DNNTrainer

trainer = DNNTrainer("1.0", "GDAX", "BTC-USD")

# Run trainer with x epochs and x hrs of data
trainer.train(20, 100)