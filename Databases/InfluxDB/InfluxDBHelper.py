from Databases.DatabaseHelper import DatabaseHelper
from influxdb import InfluxDBClient
import logging
import datetime
import time


class InfluxDBHelper(DatabaseHelper):

    # Define HOST and PORT for InfluxDB server
    _INFLUX_HOST = '127.0.0.1'
    _INFLUX_PORT = 8086

    # Define class methods
    client = None

    # Define logger
    logger = logging.getLogger(__name__)

    # Connect to the database
    def connect(self, db_name):

        if not self.client:
            self.client = InfluxDBClient(self._INFLUX_HOST, self._INFLUX_PORT, database=db_name)

        db_list = list(map(lambda x: x['name'], self.client.get_list_database()))
        if db_name not in db_list:
            self.logger.info("Creating database ({})".format(db_name))
            self.client.create_database(db_name)

        self.logger.info("Connected to database!")

    def disconnect(self):
        self.client = None
        self.logger.info("Disconnected from database!")

    @classmethod
    def create_entry_json(cls, measurement_name, measurement, tags, unix_time):
        return {
            'measurement': measurement_name,
            'fields': {'value': measurement},
            'tags': tags,
            'time': cls.get_string_from_time(unix_time)
        }

    # @classmethod
    # def get_time_from_string(cls, string_time):
    #     time_fmt = "%Y-%m-%dT%H:%M:%SZ"
    #     dt = datetime.datetime.strptime(string_time, time_fmt)
    #     time_tuple = dt.timetuple()
    #     epoch = time.mktime(time_tuple)
    #     return epoch
    #
    @classmethod
    def get_string_from_time(cls, unix_time):
        time_fmt = "%Y-%m-%dT%H:%M:%SZ"
        return datetime.datetime.utcfromtimestamp(unix_time).strftime(time_fmt)



