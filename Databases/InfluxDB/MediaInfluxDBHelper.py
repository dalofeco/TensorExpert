"""
MediaInfluxDBHelper.py by Dalofeco

The MediaInfluxDBHelper class provides base functionality data access stored
within the InfluxDB instance.

"""

from Databases.InfluxDB.InfluxDBHelper import InfluxDBHelper
from Constants.MediaSources import MediaSources
from utils import Safe
import logging


# Database helper class for handling the MediaAgent via using the MediaSources
# database and information, providing convenient update and read functions
class MediaInfluxDBHelper(InfluxDBHelper):

    # Define error message codes
    _ENTRY_EXISTS_ERROR = -1

    # Define expected keys for each entry as a class variable
    _EXPECTED_ENTRY_KEYS = ['title', 'author', 'summary', 'published', 'tags', 'url', 'source']

    # Database keys
    _DB_NAME = "NEWS"

    # Define the logger instance
    logger = logging.getLogger(__name__)

    # Constructor for creating an instance of MediaInfluxDBHelper
    # Initializes a connection to the MongoDB server 
    #
    # PARAMETERS:
    #   source_name: <string> defines source name for data
    #   url: <string> url of source 
    #
    def __init__(self, source_name=None):

        super().__init__()

        # Save the source name for logging
        self.source_name = source_name

        # Check if source name supplied
        if source_name:

            # Check exchange is supported
            if source_name not in MediaSources['RSS'].keys():
                # Log error and raise exception
                self.logger.error("Media source not supported: {}".format(source_name))
                raise Exception("Media source not supported: {}".format(source_name))

            # Connect to database, source name collection
            self.connect(self._DB_NAME)

        else:
            raise Exception("Must provide media source!")

    # Adds a new media entry object to the active database
    #
    # PARAMETERS:
    #   entry: <object> with values for new media entry to db
    #
    # RETURNS:
    #   success: <boolean> 
    #
    async def add_entry(self, entry):

        # Initialize success to false
        success = False

        # Make sure all expected values are supplied in entry
        if not (Safe.keysInDict(entry, self._EXPECTED_ENTRY_KEYS)):

            # Log and raise exception w/error msg
            err_msg = "New entry does not contain all expected values."
            self.logger.error(err_msg)
            raise Exception(err_msg)

        # All expected values present
        else:
            # Get time from entry object
            published_time = entry['published']

            # Compile the measurement values
            entry_values = {
                "title": entry['title'],
                "author": entry['author'],
                "summary": entry['summary'],
                "url": entry['url'],
                "tags": entry['tags'],
            }

            # Create the entry tags object with source
            entry_tags = {
                "source": entry['source']
            }

            # Add all custom article tags as "TRUE"
            for tag in entry['tags']:
                entry_tags[tag] = "TRUE"

            # Create the JSON for entry point
            db_entry = self.create_entry_json("article", entry_values, entry_tags, published_time)

            # Write out all the points via queue
            self.queue_entry([db_entry])

            # Mark success
            success = True

        return success

    #
    # Deletes an entry from the database
    #
    # PARAMETERS:
    #   time: time in UNIX seconds
    #
    async def del_entry(self, timeID):

        # Initialize success to false
        success = False
        return success