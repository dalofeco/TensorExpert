/*
    ModelActions.js

    Defines state altering and thunk actions for external communications related to models.

 */

import {ModelActionTypes} from '../constants/ActionTypes';
import {ModelsContainerModes} from "../constants/ContainerModes";
import {DisplayErrorAction} from "./UIActions";

export const ModelsLoadingAction = (loading) => {
    return {
        type: ModelActionTypes.MODELS_LOADING,
        loading: loading,
    };
};

export const ModelsRefreshAction = (models) => {
    return {
        type: ModelActionTypes.MODELS_REFRESH,
        models,
    };
};

export const ModelCreateModeAction = () => {
    return {
        type: ModelActionTypes.MODEL_CREATE_MODE,
        mode: ModelsContainerModes.CREATE_MODE,
    };
};

export const ModelInspectModeAction = (model_id) => {
    return {
        type: ModelActionTypes.MODEL_INSPECT_MODE,
        mode: ModelsContainerModes.INSPECT_MODE,
        targetID: model_id,
    };
};

export const ModelCardsModeAction = () => {
    return {
        type: ModelActionTypes.MODEL_CARDS_MODE,
        mode: ModelsContainerModes.CARDS_MODE,
    };
};

export const ModelCreateAction = () => {
    return {
        type: ModelActionTypes.MODEL_CREATE,
    }
};

export const ModelUpdateAction = () => {
    return {
        type: ModelActionTypes.MODEL_UPDATE,
    }
};

export const ModelDeleteAction = () => {
    return {
        type: ModelActionTypes.MODEL_DELETE,
    }
};


// Create modelDetails 'thunk' action
export const ModelCreate = (modelDetails) => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(ModelsLoadingAction(true));

        // Define request options
        const url = "/data/models/create";
        const options = {
            method: "POST",
            credentials: 'same-origin',
            body: JSON.stringify(modelDetails),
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
        }).then((response) => {

            // If error is specified
            if (response.error) throw Error(response.error);

            // Dispatch create action (success)
            else if (response.success) {
                dispatch(ModelCreateAction());
                resolve();

            } else throw Error("Unknown response received")

            // Catch errors with global error display action
        }).catch((msg) => {
            dispatch(ModelsLoadingAction(false));
            reject(msg);
        });
    });
};

// Create modelDetails 'thunk' action
export const ModelUpdate = (modelDetails) => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(ModelsLoadingAction(true));

        // Define request options
        const url = "/data/models/update";
        const options = {
            method: "POST",
            credentials: 'same-origin',
            body: JSON.stringify(modelDetails),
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
        }).then((response) => {

            // If error is specified
            if (response.error) throw Error(response.error);

            // Dispatch create action (success)
            else if (response.success) {
                dispatch(ModelUpdateAction());
                resolve();
            }

            // Catch errors with global error display action
        }).catch((msg) => {
            dispatch(ModelsLoadingAction(false));
            reject(msg);
        });
    });
};

// Delete models 'thunk' action
export const ModelsDelete = (models) => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(ModelsLoadingAction(true));

        const jsonMsg = {selection: models};

        // Define request options
        const url = "/data/models/delete";
        const options = {
            method: "POST",
            credentials: 'same-origin',
            body: JSON.stringify(jsonMsg),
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
        }).then((response) => {

            // If error is specified
            if (response.error) throw Error(response.error);

            // Dispatch create action (success)
            else if (response.success) {
                dispatch(ModelDeleteAction());
                resolve();
            }

            // Catch errors with global error display action
        }).catch((msg) => {
            dispatch(ModelsLoadingAction(false));
            reject(msg);
        });
    });
};

// Refresh models 'thunk' Action
export const RefreshModels = () => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(ModelsLoadingAction(true));

        // Define request options
        const url = "/data/models";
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
                throw Error(response.statusText);
            }

            return response.json();


        // Update the local models
        }).then((models) => {

            // If models are specified
            if (models) {

                // Dispatch refresh models and resolve
                dispatch(ModelsRefreshAction(models));
                resolve()
            }

        // Catch errors with global error display action
        }).catch((msg) => {
            // Dispatch loading action to stop loading
            dispatch(ModelsLoadingAction(false))
            reject(msg);
        });
    });
};
