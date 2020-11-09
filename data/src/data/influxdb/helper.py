import asyncio

from data.helper import DatabaseHelper
from influxdb import InfluxDBClient
import multiprocessing
import concurrent.futures
import logging
import datetime
import time


class InfluxDBHelper(DatabaseHelper):
    # Define HOST and PORT for InfluxDB server
    _INFLUX_HOST = "192.168.0.105"
    _INFLUX_PORT = 8086

    # Define class instance
    client = None
    client_writer = None
    client_reader = None

    # Define asyncio thread pool executor
    executor = None

    # Define logger
    logger = logging.getLogger(__name__)

    # Constructor
    def __init__(self, db_name):

        # Define the thread pool executor for client actions
        self.executor = concurrent.futures.ThreadPoolExecutor()
        self.connect(db_name)

    # Connect to the database
    def connect(self, db_name: str, auto_create=False):

        if not self.client:

            # Connect the influxdb client
            self.client = InfluxDBClient(
                self._INFLUX_HOST, self._INFLUX_PORT, database=db_name
            )

        db_list = list(map(lambda x: x["name"], self.client.get_list_database()))
        if db_name not in db_list:
            if not auto_create:
                raise Exception("Could not connect to non-existing database!")
            self.logger.info("Creating database ({})".format(db_name))
            self.client.create_database(db_name)

        self.logger.info("Connected to database!")

    def disconnect(self):
        self.client = None
        self.logger.info("Disconnected from database!")

    async def add_entry(self, entry):
        loop = asyncio.get_event_loop()
        task = loop.run_in_executor(self.executor, self.client.write_points, entry)
        await asyncio.wait({task})

    async def query(self, query):
        loop = asyncio.get_event_loop()
        task = loop.run_in_executor(self.executor, self.client.query, query)
        completed, pending = await asyncio.wait({task})
        if task in completed:
            return completed.pop().result()

    @classmethod
    def create_entry_json(cls, measurement_name, measurements, tags, unix_time):
        return {
            "measurement": measurement_name,
            "fields": measurements,
            "tags": tags,
            "time": cls.get_string_from_time(unix_time),
        }

    @classmethod
    def get_string_from_time(cls, unix_time):
        time_fmt = "%Y-%m-%dT%H:%M:%SZ"
        return datetime.datetime.utcfromtimestamp(unix_time).strftime(time_fmt)