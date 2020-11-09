"""
Exceptions.py

Defines application exceptions.

"""


# Base Exception
class TensorExpertException(Exception):
    pass


# Unaccepted media source passed to AgentManager
class InvalidMediaSourceException(TensorExpertException):
    pass


# Base Agent Exceptions
class AgentException(TensorExpertException):
    pass


# RSS Media Agent Exceptions
class RSSMediaAgentException(AgentException):
    pass


# RSS HTTP Exception (error in http connection)
class RSSHTTPException(RSSMediaAgentException):
    pass


# Invalid response from RSS
class InvalidRSSResponseException(RSSMediaAgentException):
    pass


# InfluxDB Exceptions
class InfluxDBException(TensorExpertException):
    pass


# Invalid metric passed to query
class InvalidMetricException(InfluxDBException):
    pass


class InvalidCurrencyPairException(InfluxDBException):
    pass


class InvalidExchangeException(InfluxDBException):
    pass


# Dataset Exceptions
class DatasetException(TensorExpertException):
    pass


class InsufficientMetadataException(DatasetException):
    pass
