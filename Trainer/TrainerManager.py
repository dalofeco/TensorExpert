'''

TrainerManager.py by Dalofeco

The TrainerManager class is the dedicated interface to manage
Trainer instances.

February 2019

'''
import asyncio

from Trainer.SequentialModelTrainer import SequentialModelTrainer
from utils.Logger import Logger
from utils import Safe
import json
import os


class TrainerManager:

    # Define directory for trainers
    TRAINERS_DIR = "Trainer/Trainers/"

    def __init__(self):

        # Define logger instance
        self.LOGGER = Logger("TrainerManager")

        # Define empty trainers dict
        self.trainers = {}

    #
    # Create a trainer from specified details and save it
    #
    def createTrainer(self, trainer_id, details):

        # Assume unsuccessful
        success = False

        # Make sure required type is specified
        if 'type' in details:

            # SequentialModelTrainer type
            if details['type'] == "SEQUENTIAL_MODEL_TRAINER":

                # Make sure all keys supplied
                if Safe.keysInDict(details, SequentialModelTrainer.EXPECTED_DETAILS):

                    # Create the trainer instance and save it
                    trainer = SequentialModelTrainer(trainer_id, details)

                    # Save trainer and add to local dict if successful
                    if self._saveTrainer(trainer):
                        self.trainers[trainer_id] = trainer
                        success = True

                    else:
                        self.LOGGER.logError("Could not save trainer")
                else:
                    self.LOGGER.logError("Insufficient details provided to create SequentialModelTrainer")
            else:
                self.LOGGER.logError("Did not recognize trainer type!")
        else:
            self.LOGGER.logError("Did not specify crucial field: type")

        return success

    #
    # Get summaries for each loaded trainer
    #
    def getTrainerSummaries(self):

        # Define empty summary dict
        summaries = {}

        # Add details dict to for each trainer_id loaded
        for trainer_id in self.trainers:
            summaries[trainer_id] = self.trainers[trainer_id].export()

        return summaries
    #
    # Saves trainer to disk
    #
    def _saveTrainer(self, trainer):

        # Assume no success
        success = False

        # Generate details
        details = trainer.export()

        # Generate trainer path
        trainer_path = self.TRAINERS_DIR + trainer.trainer_id

        # Make sure no trainer is being overwritten
        if not os.path.isfile(trainer_path):
            with open(trainer_path, 'w+') as trainer_file:
                trainer_file.write(json.dumps(details))
                trainer_file.close()
                success = True

        return success

    #
    # Load all trainers from disk
    #
    def loadTrainers(self, force_reload=True):

        if force_reload:
            self.trainers = {}

        # Iterate through trainer_ids from trainers directory
        for trainer_id in os.listdir(self.TRAINERS_DIR):

            # Make sure not already loaded
            if trainer_id not in self.trainers:

                # Try to load the trainer
                trainer = self.loadTrainer(trainer_id)

                # Load dataset into class if valid
                if trainer:
                    self.trainers[trainer_id] = trainer

                # Wipe it because file existed and is probably bad
                else:
                    self.deleteTrainer(trainer_id)

    #
    # Load trainer from disk
    #
    @staticmethod
    def loadTrainer(trainer_id):

        # Assume no success
        trainer = None

        # Define trainer path
        trainer_path = TrainerManager.TRAINERS_DIR + trainer_id

        # Catch json decoding errors
        try:

            # Make sure it is a file
            if os.path.isfile(trainer_path):

                # Open the file
                with open(trainer_path) as trainer_file:
                    # Load details from json
                    trainer_details = json.loads(trainer_file.read())
                    trainer_file.close()

                # Make sure type is specified
                if 'type' in trainer_details:

                    # Sequential model trainer
                    if trainer_details['type'] == "SEQUENTIAL_MODEL_TRAINER":
                        # Make sure all keys are present, if so, create it
                        if Safe.keysInDict(trainer_details, SequentialModelTrainer.EXPECTED_DETAILS):
                            trainer = SequentialModelTrainer(trainer_details['trainer_id'], trainer_details)

        except json.JSONDecodeError:
            pass    # trainer_details are None already
        except FileNotFoundError:
            pass    # file not found

        return trainer

    #
    # Delete a trainer and reload
    #
    def deleteTrainer(self, trainer_id):

        # Assume no success
        success = False

        # Define filepath for id
        trainer_path = TrainerManager.TRAINERS_DIR + trainer_id

        # If the file exists
        if os.path.isfile(trainer_path):
            os.remove(trainer_path)
            success = True

        # Reload trainers
        self.loadTrainers()

        return success

    #
    # Start training a specific model
    #
    def train(self, trainer_id):

        # Assume no success
        success = False

        # If trainer id present and not already training
        if trainer_id in self.trainers:
            if not self.trainers[trainer_id].training:
                asyncio.ensure_future(self.trainers[trainer_id].train())
                success = True

        return success

    #
    # Subscribe a websocket connection to serve progress
    #
    def subscribe(self, trainer_id, socket):

        # If trainer_id in trainers
        if trainer_id in self.trainers:

            # Get trainer from trainers store
            trainer = self.trainers[trainer_id]

            # Add socket parameter to trainer to subscribe writes
            trainer.socket = socket

            # Write out previous logged content
            socket.write_message({'message': trainer.getLogs()})

    #
    # Unsubscribe trainer from socket
    #
    def unsubscribe(self, trainer_id):

        # If trainer_id in trainers
        if trainer_id in self.trainers:

            # Set socket property to None
            self.trainers[trainer_id].socket = None




