from Agents.AgentManagerServer import AgentManagerServer
import faulthandler
import logging

# Main Execution
if __name__ == '__main__':

    # Get logger and set level
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Define formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # Define handler for file logging
    file_handler = logging.FileHandler('Logs/Agents.log')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Define handler for console logging
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Apply handlers to root logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    with open("Logs/TE-dump.log", "w+") as dumpFile:
        faulthandler.enable(file=dumpFile)

        # Define an agent manager server and start it
        agentManagerServer = AgentManagerServer()
        agentManagerServer.start()

        faulthandler.disable()
        dumpFile.close()
