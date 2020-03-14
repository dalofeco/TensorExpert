/*
    TrainerActions.js

    Defines state altering and thunk actions for external communications related to trainers.

 */

import { TrainerActionTypes } from '../constants/ActionTypes';
import { TrainersContainerModes } from "../constants/ContainerModes";

export const TrainersLoadingAction = (loading) => {
    return {
        type: TrainerActionTypes.TRAINERS_LOADING,
        loading: loading,
    };
};

export const TrainersRefreshAction = (trainers) => {
    return {
        type: TrainerActionTypes.TRAINERS_REFRESH,
        trainers,
    };
};

export const TrainerCreateModeAction = () => {
    return {
        type: TrainerActionTypes.TRAINER_CREATE_MODE,
        mode: TrainersContainerModes.CREATE_MODE,
    };
};

export const TrainerTrainModeAction = (trainer_id) => {
    return {
        type: TrainerActionTypes.TRAINER_TRAIN_MODE,
        mode: TrainersContainerModes.TRAIN_MODE,
        targetID: trainer_id,
    };
};

export const TrainerInspectModeAction = (trainer_id) => {
    return {
        type: TrainerActionTypes.TRAINER_INSPECT_MODE,
        mode: TrainersContainerModes.INSPECT_MODE,
        targetID: trainer_id,
    };
};

export const TrainerCardsModeAction = () => {
    return {
        type: TrainerActionTypes.TRAINER_CARDS_MODE,
        mode: TrainersContainerModes.CARDS_MODE,
    };
};

export const TrainerStartAction = () => {
    return {
        type: TrainerActionTypes.TRAINER_START,
    };
};

export const TrainerCreateAction = () => {
    return {
        type: TrainerActionTypes.TRAINER_CREATE,
    };
};

export const TrainersDeleteAction = () => {
    return {
        type: TrainerActionTypes.TRAINERS_DELETE,
    }
};

//
// Create a trainer from details dict
//
export const CreateTrainer = (details) => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Set loading mode
        dispatch(TrainersLoadingAction(true));

        // Define request options
        const url = "/data/trainers/create";
        const options = {
            method: "POST",
            body: JSON.stringify(details),
            credentials: 'same-origin',
            mode: 'same-origin',
            referrer: "no-referrer",
            headers: {
                "Content-Type": "application/json"
            },
        };

        // Fetch url and handle response
        fetch(url, options).then((response) => {

            // If error in response, throw with msg for handler
            if (!response.ok) {
                throw Error(response.statusText);
            }

            return response.json();


            // Parse the response and redirect if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {success} = response;
            const {error} = response;

            // If operation was successful
            if (success) {

                // Trainer created action
                dispatch(TrainerCreateAction());

                // Navigate to cards mode
                dispatch(TrainerCardsModeAction());

                // Resolve promise
                resolve();

            } else if (error) throw Error(error);

        // Catch errors to reject
        }).catch((msg) => {
            // Dispatch loading action to stop loading
            dispatch(TrainersLoadingAction(false));
            // Reject with err msg
            reject(msg)
        })
    })
};

// Delete datasets 'thunk' action
export const DeleteTrainers = (trainers) => {
    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(TrainersLoadingAction(true));

        const jsonMsg = {selection: trainers};

        // Define request options
        const url = "/data/trainers/delete";
        const options = {
            method: "POST",
            body: JSON.stringify(jsonMsg),
            credentials: 'same-origin',
            mode: 'same-origin',
            referrer: "no-referrer",
            redirect: "follow",
            headers: {
                "Content-Type": "application/json"
            },
        };

        // Fetch url and handle response
        fetch(url, options).then((response) => {

            // If error in response, throw with msg for handler
            if (!response.ok) throw Error(response.statusText);

            return response.json();


            // Parse the response and redirect if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {success} = response;
            const {error} = response;

            // If successful
            if (success) {

                // Dataset created action
                dispatch(TrainersDeleteAction());

                // Resolve promise
                resolve();

                // If error reject it
            } else if (error) throw Error(error);

            // Catch errors by rejecting promise and stopping loading
        }).catch((msg) => {
            dispatch(TrainersLoadingAction(false));
            reject(msg);
        });
    });
};

// Delete datasets 'thunk' action
export const StartTrainer = (trainer_id) => {
    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(TrainersLoadingAction(true));

        const jsonMsg = {trainer_id: trainer_id};

        // Define request options
        const url = "/data/trainers/startTrainer";
        const options = {
            method: "POST",
            body: JSON.stringify(jsonMsg),
            credentials: 'same-origin',
            mode: 'same-origin',
            referrer: "no-referrer",
            redirect: "follow",
            headers: {
                "Content-Type": "application/json"
            },
        };

        // Fetch url and handle response
        fetch(url, options).then((response) => {

            // If error in response, throw with msg for handler
            if (!response.ok) throw Error(response.statusText);

            return response.json();


            // Parse the response and redirect if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {success} = response;
            const {error} = response;

            // If successful
            if (success) {

                // Dataset created action
                dispatch(TrainerStartAction());

                // Resolve promise
                resolve();

                // If error reject it
            } else if (error) throw Error(error);

            // Catch errors by rejecting promise and stopping loading
        }).catch((msg) => {
            dispatch(TrainersLoadingAction(false));
            reject(msg);
        });
    });
};

//
// Refresh trainers in store
//
export const RefreshTrainers = () => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Set loading mode
        dispatch(TrainersLoadingAction(true));

        // Define request options
        const url = "/data/trainers";
        const options = {
            method: "GET",
            credentials: 'same-origin',
            mode: 'same-origin',
            referrer: "no-referrer",
            headers: {
                "Content-Type": "application/json"
            },
        };

        // Fetch url and handle response
        fetch(url, options).then((response) => {

            // If error in response, throw with msg for handler
            if (!response.ok) {
                console.log(response);
                throw Error(response.statusText);
            }

            return response.json();


            // Parse the response and redirect if needed
        }).then((trainers) => {

            // If url is specified
            if (trainers) {

                // Successfully refreshed
                dispatch(TrainersRefreshAction(trainers));
                resolve();

            } else reject();

        // Catch errors with global error display action
        }).catch((msg) => {
            // Dispatch loading action to stop loading
            dispatch(TrainersLoadingAction(false));
            // Reject with err msg
            reject(msg)
        })
    })
};
