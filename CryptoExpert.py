from Agents.AgentManagerServer import AgentManagerServer
import faulthandler

# Main Execution
if __name__ == '__main__':

    with open("Logs/TE-dump.log", "w+") as dumpFile:
        faulthandler.enable(file=dumpFile)

        # Define an agent manager server and start it
        agentManagerServer = AgentManagerServer()
        agentManagerServer.start()

        faulthandler.disable()
        dumpFile.close()
