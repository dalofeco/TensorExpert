/*
    DatasetActions.js

    Defines state altering and thunk actions for external communications related to datasets.

 */

import {DatasetActionTypes} from '../constants/ActionTypes';
import {DisplayErrorAction} from "./UIActions";
import {DatasetsContainerModes} from "../constants/ContainerModes";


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

export const DatasetSelectAction = (dataset) => {
    return {
        type: DatasetActionTypes.DATASET_SELECT,
        dataset,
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

export const DatasetCardsModeAction = () => {
    return {
        type: DatasetActionTypes.DATASET_CARDS_MODE,
        mode: DatasetsContainerModes.CARDS_MODE,
    };
};



// Refresh databases 'thunk' Action
export const RefreshDatasets = () => {

    return (dispatch) => {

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
            if (!response.ok) {
                console.log(response);
                throw Error(response.statusText);
            }

            return response.json();


            // Parse the response and redirect if needed
        }).then((datasets) => {

            // If url is specified
            if ( datasets )

            // Login true
                dispatch(RefreshDatasetsAction(datasets));
        })

        // Catch errors with global error display action
            .catch((msg) => {
                console.log(msg);

                // And display error message
                dispatch(DisplayErrorAction(true, msg));

                throw Error(msg);

                // Dispatch loading action to stop loading
            }).then(() => dispatch(DatasetsLoadingAction(false)));

    }
};
