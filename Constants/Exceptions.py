"""
Exceptions.py

Defines application exceptions.

"""


# Base Exception
class TensorExpertException(Exception):
    pass


# Unaccepted exchange passed to AgentManager
class InvalidExchangeException(Exception):
    pass


# Unaccepted media source passed to AgentManager
class InvalidMediaSourceException(Exception):
    pass


# Base Agent Exceptions
class AgentException(TensorExpertException):
    pass


# RSS Media Agent Exceptions
class RSSMediaAgentException(AgentException):
    pass


class RSSHTTPException(RSSMediaAgentException):
    pass


# Invalid response from RSS
class InvalidRSSResponseException(RSSMediaAgentException):
    pass
