/*
    DatasetActions.js

    Defines state altering and thunk actions for external communications related to datasets.

 */

import {DatasetActionTypes} from '../constants/ActionTypes';
import {DisplayErrorAction} from "./UIActions";
import {DatasetsContainerModes} from "../constants/ContainerModes";
import {Ref} from "semantic-ui-react";


export const DatasetsLoadingAction = (loading) => {
    return {
        type: DatasetActionTypes.DATASETS_LOADING,
        loading: loading,
    };
};

export const RefreshDatasetsAction = (datasets) => {
    return {
        type: DatasetActionTypes.DATASETS_REFRESH,
        datasets,
    };
};

export const DatasetCreateModeAction = () => {
    return {
        type: DatasetActionTypes.DATASET_CREATE_MODE,
        mode: DatasetsContainerModes.CREATE_MODE,
    };
};

export const DatasetInspectModeAction = (dataset_id) => {
    return {
        type: DatasetActionTypes.DATASET_INSPECT_MODE,
        mode: DatasetsContainerModes.INSPECT_MODE,
        targetID: dataset_id,
    };
};

export const DatasetDataUpdateAction = (datasetID, data) => {
    return {
        type: DatasetActionTypes.DATASET_DATA_UPDATE,
        data,
        datasetID,
    }
};

export const DatasetCardsModeAction = () => {
    return {
        type: DatasetActionTypes.DATASET_CARDS_MODE,
        mode: DatasetsContainerModes.CARDS_MODE,
    };
};

export const DatasetCreateAction = () => {
    return {
        type: DatasetActionTypes.DATASET_CREATE,
    }
};

export const DatasetsDeleteAction = () => {
    return {
        type: DatasetActionTypes.DATASETS_DELETE,
    }
};


// Create database 'thunk' action
export const CreateDataset = (details) => {
    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(DatasetsLoadingAction(true));

        details['type'] = "CryptoDataset";

        // Define request options
        const url = "/data/datasets/create";
        const options = {
            method: "POST",
            body: JSON.stringify(details),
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

            // Parse the response and check for err or success if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {success} = response;
            const {error} = response;

            // If successful
            if (success) {

                // Dataset created action
                dispatch(DatasetCreateAction());

                // Navigate to cards
                dispatch(DatasetCardsModeAction());

                // Resolve promise
                resolve()

                // If error reject it
            } else if (error) throw Error(error);

            // Catch errors by rejecting promise and stopping loading
        }).catch((msg) => {
            dispatch(DatasetsLoadingAction(false));
            reject(msg);
        });
    });
};

// Delete datasets 'thunk' action
export const DeleteDatasets = (datasets) => {
    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(DatasetsLoadingAction(true));

        const jsonMsg = {selection: datasets};

        // Define request options
        const url = "/data/datasets/delete";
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
                dispatch(DatasetsDeleteAction());

                // Resolve promise
                resolve();

                // If error reject it
            } else if (error) throw Error(error);

            // Catch errors by rejecting promise and stopping loading
        }).catch((msg) => {
            dispatch(DatasetsLoadingAction(false));
            reject(msg);
        });

    });
};

// Refresh databases 'thunk' action
export const RefreshDatasets = () => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(DatasetsLoadingAction(true));

        // Define request options
        const url = "/data/datasets";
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
            if (!response.ok) throw Error(response.statusText)

            return response.json();


            // Parse the response and redirect if needed
        }).then((datasets) => {

            const {error} = datasets;
            if (error) reject(error);

            // If datasets data is specified
            else if (datasets) {
                // Refresh the datasets in store
                dispatch(RefreshDatasetsAction(datasets));
                resolve()
            }

            // Catch errors by rejecting promise and stopping loading
        }).catch((msg) => {
            dispatch(DatasetsLoadingAction(false));
            reject(msg);
        });
    });
};


// Refresh databases 'thunk' action
export const GetDatasetData = (datasetID) => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(DatasetsLoadingAction(true));

        // Define request options
        const url = "/data/datasets/data/" + datasetID;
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
            if (!response.ok) throw Error(response.statusText);

            return response.json();

            // Parse the response and redirect if needed
        }).then((data) => {

            // If error is specified
            const {error} = data;
            if (error) throw Error(error);

            else {
                // Got dataset data
                dispatch(DatasetDataUpdateAction(datasetID, data));
                resolve()
            }

        // Catch errors by rejecting promise and stopping loading
        }).catch((msg) => {
            dispatch(DatasetsLoadingAction(false));
            reject(msg);
        });
    });
};
