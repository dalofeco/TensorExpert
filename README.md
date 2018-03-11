# CryptoExpert

CryptoExpert is a system that collects and analyzes data from live market feeds in an attempt to predict future prices and simulate (or execute) actual trades.



- GDAX Exchange Support (BTC-USD, ETH-USD, LTC-USD)



### Components

##### Agents

​	An agent for each data source is defined to collect data and use a database helper to store it. 

##### Analytics

​	Logistics for data analytics are located under the analytics package. `WiseGuy`, the "all knowing guy", is one of the key components of the decision making algorithms for trading.

##### Database Helpers

​	Under the `databases` folder, the database helpers provide convenient access to the databases with high level interfaces.

##### Traders

​	Different types of traders are found under the `Traders` directory. 

##### Utils

​	As the name suggests, utility classes are included within. Most importantly, the `Safe` class, which provides safe input validation, and the `Color` class, for convenient access to UNIX command line output color codes.

##### Web Interface (COMING SOON)

​	The web interface components for visualization of data will be under the `WebInterface` folder.



### Python Dependencies

- Python 3.5+
- Asyncio
- Websockets
- PyMongo



### External Dependencies

- MongoDB Server
- Active connection to GDAX exchange

