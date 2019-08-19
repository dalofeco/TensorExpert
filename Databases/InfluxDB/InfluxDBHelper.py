import asyncio

from Databases.DatabaseHelper import DatabaseHelper
from influxdb import InfluxDBClient
import multiprocessing
import concurrent.futures
import logging
import datetime
import time


class InfluxDBHelper(DatabaseHelper):
    # Define HOST and PORT for InfluxDB server
    _INFLUX_HOST = 'influxdb'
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
    def connect(self, db_name):

        if not self.client:

            # Connect the influxdb client
            self.client = InfluxDBClient(self._INFLUX_HOST, self._INFLUX_PORT, database=db_name)

            # Create the client writer process and start it
            # self.client_writer = ClientWriter(self.client)
            # self.client_writer.start()

        db_list = list(map(lambda x: x['name'], self.client.get_list_database()))
        if db_name not in db_list:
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
            'measurement': measurement_name,
            'fields': measurements,
            'tags': tags,
            'time': cls.get_string_from_time(unix_time)
        }

    @classmethod
    def get_string_from_time(cls, unix_time):
        time_fmt = "%Y-%m-%dT%H:%M:%SZ"
        return datetime.datetime.utcfromtimestamp(unix_time).strftime(time_fmt)


# Create an InfluxDB client non-blocking query reader process
class ClientReader(multiprocessing.Process):
    """
    Wraps the client reader in an async process loop using a job queue
    """

    def __init__(self, client, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.queue = multiprocessing.Queue()
        self.client = client

    # Queues a query
    def queue_query(self, query, result_queue):
        self.queue.put((query, result_queue))

    # Process a query and return the result
    def process_query(self, query):
        return self.client.query(query)

    # Runs forever
    def run(self):
        while True:
            query, result_queue = self.queue.get()
            result = self.process_query(query)
            result_queue.put(result)


# Create an InfluxDB client non-blocking writer process
class ClientWriter(multiprocessing.Process):
    """
    Wraps the client writer in an async process loop using a job queue
    """

    def __init__(self, client, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.queue = multiprocessing.Queue()
        self.client = client

    # Sends a job
    def queue_entry(self, entry, *args):
        self.queue.put(entry)

    # Writes the entry using the sync influxdb client
    def write_entry(self, entry):
        self.client.write_points(entry)

    # Runs forever
    def run(self):
        while True:
            entry = self.queue.get()
            self.write_entry(entry)
