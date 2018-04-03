#
# LOGGER.py
#

import time, datetime

# Handles logging methods for conveniences
class Logger():
    
    LOG_DIR = "Logs/"
    
    # Constructor
    def __init__(self, tag, console=True):
    
        # Save the tag, must be a string
        if (isinstance(tag, str)):
            self._TAG = tag
        else:
            self._TAG = "LOGGER"
            
        # Save option for console printing
        self._CONSOLE = console;
    
    
    # Function for logging messages to files or console
    # 
    # PARAMETERS:
    #   message: <string> - Message content
    #   file: <boolean> - Specify whether to write out to log file
    #
    def log(self, message, file=False):
    
        # Construct the log message
        logMessage = self.getTimeString() + " [" + self._TAG + "]: " + message
    
        # If console printing is active, print the log string
        if (self._CONSOLE):
            print(logMessage);

        # Only log to file if option is specified
        if (file):

            # Open log file
            with open(self.LOG_DIR + self._TAG + ".log", "a+") as logFile:

                # Write log message and close the file
                logFile.write(logMessage + "\n")
                logFile.close()
            
                
    # Returns a time string for logging
    def getTimeString(self):
        return datetime.datetime.today().strftime("(%m/%d/%y - %H:%M:%S)")