# TensorExpert

TensorExpert is a system that collects and analyzes data from live market feeds and media sources in an attempt to find correlations through statistical analysis and machine learning techniques to predict future prices and simulate (or execute) actual trades.

The real goal of this system is to provide a platform in which to experiment with different datasets, models, and training algorithms to produce optimal neural network models.



- GDAX Exchange Support (Feb 2018)
- BINANCE Exchange Support (Apr 2018)
- RSS News Feed Support (Sep 2018)
- REACT Web Interface (Jan 2019)
- Dataset & Model Creation via UI (Feb 2019)



### Components

##### Accounts

Defines a generic extendible `Account` as a base model for every user of the UI system. A `Wallet` and `Transaction` is also defined to ease the modeling of a user's activity. The defined `AccountManager` can be used by other components to access Account information through the `AccountMongoHelper` found in the `database` directory. 
 

##### Agents

An agent for each type of data source is defined to collect data and use a database helper to store it. An `AgentManager` is defined to manage multiple agents at once. The agents implemented are listed below:

- **CryptoAgent**
    - **GDAXAgent**
    - **BinanceAgent**
- **MediaAgent**
    - **RSSAgent**
    

##### Analytics

Logistics for data analytics are located under the analytics package. One of the key components of the decision making algorithms for trading is `WiseGuy` , the "all knowing guy" who makes the decision. The `CryptoAnalytics`  class provides access to stored crypto data and simple convenient data analysis functions.


##### Authenticator

The `Authenticator` class provides authentication methods, and uses the `AuthMongoHelper` from `databases` to store and retrieve the data. Credentials are securely hashed and salted using `SHA-512` with 1024 iterations before storing in the MongoDB server. 


##### Constants

All application constant values that are shared accross modules are included here.


##### Databases

Under the `databases` folder, supported exchange and currency pair definitions can be found within `CurrencyPairs.py` and `Exchanges.py`. The database helpers listed below provide convenient access to the databases with high level interfaces that assure proper schema and optimal operations.

- **MongoHelper**: Base class implementation for a MongoHelper
    - **AccountsMongoHelper**: Provides account database access for information update/retrieval.
    - **AuthMongoHelper**: Provides an interface to access authentication data.
    - **CryptoAgentMongoHelper**: Provides writing methods for CryptoAgents to save CryptoTicker data.
    - **MediaAgentMongoHelper**: Provides writing methods for MediaAgents to save media data.
    - **CryptoMongoHelper**: Provides accessor methods for CryptoTicker data.


##### Datasets

Under the `datasets` folder, there are several implementations for automating the generation of a dataset capable of generating a `tf.data` input pipeline. The `TimeSeriesDataset` class defines a time series, further subclassed by the `CryptoDataset`, which automatically generates datasets for given time intervals using a `CryptoMongoHelper`.


##### Documentation

This folder provides diagrams as `.vsdx` documents for Microsoft Visio or `.pdf` documents that aid in achieving a wholesome understanding of the TensorExpert system.


##### Logs

Logs are stored within this directory. No code or dependencies should be in here.


##### Models

Models are defined in a base class and expanded to different types. Currently, only `SequentialModel` is implemented. These are made to be generated from the web interface, and are capable of generating TensorFlow models for training.


##### Traders

Different types of traders that focus on different techniques will be found under the `Traders` directory. 


##### Trainer 

The trainer package includes trainers for different types of models (early stages).


##### Utils

As the name suggests, utility classes are included within. Most importantly, the `Safe` class, which provides safe input validation, the `Logger` class providing convenient console and file logging, and the `Color` class, for convenient access to UNIX command line output color codes. 


##### Web Interface

`TensorExpertServer` defines a class that uses the Tornado framework to serve an authenticated web interface.


### Dependencies

- Python 3.5+
- MongoDB Server
- MongoDB Compass (optional for visualization of data)


#### Python Dependencies

Python dependencies can be installed by running `pip install -r requirements.txt` on the root folder of the repository. Nonetheless, they are listed below:

- TensorFlow
- PyMongo
- Tornado
- Websockets
- Feedparser
- Tweepy


Last updated: Feb 11, 2019