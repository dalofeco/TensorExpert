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
        for model_id in self.models:
            summaries[model_id] = self.models[model_id].export()

        return summaries

    #
    # Loads models from disk
    #
    def loadModels(self, force_reload=True):

        if force_reload:
            self.models = {}

        for model_id in os.listdir(self.MODELS_DIR):

            # Define model path
            model_path = self.MODELS_DIR + model_id

            if os.path.isfile(model_path):

                # Attempt tp load model
                model = self.loadModel(model_id)

                # Load model into dict if it is valid
                if model:
                    self.models[model_id] = model

                # Wipe it because the path exists
                else:
                    self._deleteModel(model_id)

    #
    # Loads single model from disk
    #
    @staticmethod
    def loadModel(model_id):

        # Define model to none in case loading fails
        model = None

        # Define model path
        model_path = ModelManager.MODELS_DIR + model_id

        try:
            with open(model_path) as model_file:

                # Parse json data into dict
                data = json.load(model_file)
                model_file.close()

                # Make sure all expected values are present
                if Safe.keysInDict(data, SequentialModel.EXPECTED_GENERATE_DETAILS):
                    author = data['author']
                    variables = data['variables']
                    layers = data['layers']
                    input_units = data['input_units']
                    output_units = data['output_units']

                    # Create model and append
                    model = \
                        SequentialModel(model_id, author, layers, variables, input_units, output_units)

                else:
                    Logger.logStatic("Insufficient details to load the model!", "ModelManager")

        except OSError as e:
            Logger.logStatic("Error opening model file: {}".format(model_path), "ModelManager")

        except json.decoder.JSONDecodeError:
            pass  # self.LOGGER.log("Cannot read non-json file: {}".format(fileName))

        except Exception as e:
            Logger.logStatic("Unhandled error: {}".format(str(e)), "ModelManager")

        return model

    #
    # Save the specified model to disk
    #
    def _saveModel(self, model, overwrite=False):

        # Define success
        success = False

        # Export model data
        data = model.export()

        # Get model id
        model_id = data['model_id']

        # Define model path
        modelPath = self.MODELS_DIR + model_id

        # If path does exists
        if os.path.exists(modelPath):

            # If overwrite mode, delete it
            if overwrite:
                self._deleteModel(model_id)
            else:
                self.LOGGER.log("Could not save model. ID already taken!")

        # Make sure no model exists
        if not os.path.exists(modelPath):
            # Open file for writing and write json data
            with open(modelPath, 'w+') as model_file:
                model_file.write(json.dumps(data))
                model_file.close()
                success = True

        return success

    #
    # 
    #
    def deleteModel(self, model_id):

        # TODO: Auth checks

        # Inner class method
        return self._deleteModel(model_id)

    #
    # Deletes specified model from disk
    #
    def _deleteModel(self, model_id):

        success = False
        model_file_path = self.MODELS_DIR + model_id

        # If file exists, delete it
        if os.path.isfile(model_file_path):
            os.remove(model_file_path)
            success = True

        return success

    #
    # Updates a model from specified model details
    #
    # PARAMETERS:
    #   modelDetails: { SequentialModel.EXPECTED_GENERATE_DETAILS }
    #
    # RETURNS:
    #   success: <boolean> - success value
    #
    def updateModel(self, modelDetails):
        # Assume bad outcome
        success = False

        if Safe.keysInDict(modelDetails, SequentialModel.EXPECTED_GENERATE_DETAILS):
            model_id = modelDetails['model_id']
            author = modelDetails['author']
            variables = modelDetails['variables']
            layers = modelDetails['layers']
            input_units = modelDetails['input_units']
            output_units = modelDetails['output_units']

            model = SequentialModel(model_id, author, layers, variables, input_units, output_units)
            self._saveModel(model, overwrite=True)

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
            model_id = modelDetails['model_id']
            author = modelDetails['author']
            variables = modelDetails['variables']
            layers = modelDetails['layers']
            input_units = modelDetails['input_units']
            output_units = modelDetails['output_units']

            model = SequentialModel(model_id, author, layers, variables, input_units, output_units)
            self._saveModel(model)

            success = True

        return success
