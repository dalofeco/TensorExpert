'''
ModelManager.py by Dalofeco

The ModelManager class manages models.

February 2019
'''

from Models.SequentialModel import SequentialModel
from utils.Logger import Logger
from utils import Safe
import json
import os


class ModelManager:

    MODELS_DIR = "Models/Models/"

    # Constructor to create an instance of an model manager
    def __init__(self):

        # Create an authenticator
        self.LOGGER = Logger("ModelManager")

        # Initialize empty models dict storing models by id
        self.models = {}

        # Load models
        self.loadModels()

    # Gets the models available by name
    #
    # RETURNS:
    #   models: <dict> - contains models by name
    #
    def getModels(self):
        return self.models

    #
    # Gets the model summaries by name
    #
    # RETURNS:
    #   models: <dict> - contains models by name
    #
    def getModelSummaries(self):

        summaries = {}

        # For each model, add export as summary
        for modelID in self.models:
            summaries[modelID] = self.models[modelID].export()

        return summaries

    #
    # Loads models from disk
    #
    def loadModels(self):

        for fileName in os.listdir(self.MODELS_DIR):

            try:
                with open(self.MODELS_DIR + fileName) as modelFile:

                    # Parse json data into dict
                    data = json.load(modelFile)
                    modelFile.close()

                    # Make sure all expected values are present
                    if Safe.keysInDict(data, SequentialModel.EXPECTED_GENERATE_DETAILS):
                        modelID = data['modelID']
                        author = data['author']
                        variables = data['variables']
                        layers = data['layers']
                        input_units = data['input_units']
                        output_units = data['output_units']

                        # Create model and append
                        self.models[data['modelID']] = \
                            SequentialModel(modelID, author, layers, variables, input_units, output_units)

            except OSError as e:
                self.LOGGER.log("Error opening model file: {}".format(fileName))

            except json.decoder.JSONDecodeError:
                pass  # self.LOGGER.log("Cannot read non-json file: {}".format(fileName))

            except Exception as e:
                self.LOGGER.log("Unhandled error: {}".format(str(e)))

    #
    # Save the specified model to disk
    #
    def saveModel(self, model):

        # Define success
        success = False

        # Export model data
        data = model.export()

        # Define model path
        modelPath = self.MODELS_DIR + data['modelID']

        # If path does not exist
        if not os.path.exists(modelPath):

            # Open file for writing and write json data
            with open(modelPath, 'w+') as modelFile:
                modelFile.write(json.dumps(data))
                modelFile.close()
                success = True

        else:
            self.LOGGER.log("Could not save model. ID already taken!")

        return success

    #
    # Deletes specified model from disk
    #
    def deleteModel(self, modelID):

        success = False
        modelFilePath = self.MODELS_DIR + modelID

        # If file exists, delete it
        if os.path.isfile(modelFilePath):
            os.remove(modelFilePath)
            success = True

        return success


    #
    # Generates a model from specified model details
    #
    # PARAMETERS:
    #   modelDetails: { SequentialModel.EXPECTED_GENERATE_DETAILS }
    #
    # RETURNS:
    #   success: <boolean> - success value
    #
    def generateModel(self, modelDetails):
        # Assume bad outcome
        success = False

        if Safe.keysInDict(modelDetails, SequentialModel.EXPECTED_GENERATE_DETAILS):
            modelID = modelDetails['modelID']
            author = modelDetails['author']
            variables = modelDetails['variables']
            layers = modelDetails['layers']
            input_units = modelDetails['input_units']
            output_units = modelDetails['output_units']

            model = SequentialModel(modelID, author, layers, variables, input_units, output_units)
            self.saveModel(model)

            success = True

        return success

