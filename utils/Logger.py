#
# LOGGER.py
#
import time
import datetime
import json
from pushbullet import Pushbullet

# Handles logging methods for conveniences
class Logger:
    LOG_DIR = "Logs/"

    # Constructor
    def __init__(self, tag, console=True):

        # Save the tag, must be a string
        if isinstance(tag, str):
            self._TAG = tag
        else:
            self._TAG = "LOGGER"

        # Pushbullet client
        self.pb = None

        with open("Constants/pushbullet.json") as pushbulletKeyFile:
            pushbulletJSON = json.loads(pushbulletKeyFile.read())
            pb_api_key = pushbulletJSON['key']
            self.pb = Pushbullet(pb_api_key)

        # Save option for console printing
        self._CONSOLE = console

    #
    #
    #
    def pbPush(self, title, message):

        if self.pb:
            self.pb.push_note(title, message);

    #
    # Function for logging messages to files or console
    # 
    # PARAMETERS:
    #   message: <string> - Message content
    #   file: <boolean> - Specify whether to write out to log file
    #
    def log(self, message, file=True):

        # Construct the log message
        logMessage = self.getTimeString() + " [" + self._TAG + "]: " + message

        # If console printing is active, print the log string
        if self._CONSOLE:
            print(logMessage)

        # Only log to file if option is specified
        if file:
            # Open log file
            with open(self.LOG_DIR + self._TAG + ".log", "a+") as logFile:
                # Write log message and close the file
                logFile.write(logMessage + "\n")
                logFile.close()

    #
    # Function for logging static messages to files or console
    #
    # PARAMETERS:
    #   message: <string> - Message content
    #   file: <boolean> - Specify whether to write out to log file
    #
    @staticmethod
    def logStatic(message, tag):

        # Construct the log message
        logMessage = Logger.getTimeString() + " [" + tag + "]: " + message

        print(logMessage)

    #
    # Function for logging error messages to files or console
    #
    # PARAMETERS:
    #   message: <string> - Message content
    #
    def logError(self, message):

        # Construct the log message
        logMessage = self.getTimeString() + " [" + self._TAG + "] ERROR: " + message

        # Print the log string
        print(logMessage)

        # Pushbullet notification
        self.pbPush("ERROR", logMessage)

        # Open log file
        with open(self.LOG_DIR + self._TAG + ".log", "a+") as logFile:
            # Write log message and close the file
            logFile.write(logMessage + "\n")
            logFile.close()

        # Open errors log file
        with open(self.LOG_DIR + "errors.log", "a+") as logFile:
            # Write log message and close the file
            logFile.write(logMessage + "\n")
            logFile.close()

    #
    # Function for logging an Exception to error logs
    #
    # PARAMETERS:
    #   exception: <Exception>
    #   msg: <string>
    #
    def logException(self, exception, msg=None):

        # Construct the log message
        logMessage = ""
        tagMessage = self.getTimeString() + " [" + self._TAG + "] "

        if msg:
            logMessage += tagMessage + "EXCEPTION MSG: " + str(msg) + "\n"

        logMessage += tagMessage + "EXCEPTION (" + str(type(exception)) + ") caught: " + str(exception)

        # Pushbullet notification
        self.pbPush("EXCEPTION", logMessage)

        # Print the log string
        print(logMessage)

        # Open log file
        with open(self.LOG_DIR + self._TAG + ".log", "a+") as logFile:
            # Write log message and close the file
            logFile.write(logMessage + "\n")
            logFile.close()

        # Open errors log file
        with open(self.LOG_DIR + "errors.log", "a+") as logFile:
            # Write log message and close the file
            logFile.write(logMessage + "\n")
            logFile.close()

    # Returns a time string for logging
    @staticmethod
    def getTimeString():
        return datetime.datetime.today().strftime("(%m/%d/%y - %H:%M:%S)")
