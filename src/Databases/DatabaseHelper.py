from abc import ABC, abstractmethod


class DatabaseHelper(ABC):

    @classmethod
    @abstractmethod
    def connect(cls, db_name):
        pass

    @classmethod
    @abstractmethod
    def disconnect(cls):
        pass