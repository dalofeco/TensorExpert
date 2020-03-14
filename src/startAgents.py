from Agents.AgentManagerServer import AgentManagerServer
import faulthandler
import logging
import time
import urllib3

# Get logger and set level
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Define formatter
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Define handler for file logging
file_handler = logging.FileHandler('Logs/Agents.log')
file_handler.setLevel(logging.WARNING)
file_handler.setFormatter(formatter)

# Define handler for console logging
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

agent_manager_server = None

def start_agents(console=False):

    global agent_manager_server

    start_attempts = 0
    stop = False
    while start_attempts < 10 and not stop:

        try:
            start_attempts += 1

            with open("Logs/TE-dump.log", "w+") as dumpFile:
                faulthandler.enable(file=dumpFile)

                # Apply handlers to root logger
                logger.addHandler(file_handler)

                if console:
                    logger.addHandler(console_handler)

                # Define an agent manager server and start it
                agent_manager_server = AgentManagerServer()
                agent_manager_server.start()
                stop = True

                faulthandler.disable()
                dumpFile.close()

        except (urllib3.exceptions.ConnectionError, urllib3.exceptions.NewConnectionError,
                urllib3.exceptions.TimeoutError, urllib3.exceptions.ProtocolError,
                urllib3.exceptions.RequestError, urllib3.exceptions.ResponseError) as e:
            logger.warning(str(e))
            time.sleep(10)

        except Exception as e:
            logger.error(str(e))
            time.sleep(10)


def stop_agents():
    global agent_manager_server

    if agent_manager_server:
        agent_manager_server.stop()


# Main Execution
if __name__ == '__main__':
    start_agents(console=True)
