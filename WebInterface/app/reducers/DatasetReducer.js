/*
    DatasetReducer.js

    Defines the reducer for dataset related actions.

 */

import { DatasetActionTypes } from "../constants/ActionTypes";
import { DatasetState } from "../constants/States";

const DatasetReducer = (state = DatasetState(), action) => {

    switch (action.type) {

        // Authenticated state change action
        case DatasetActionTypes.DATASETS_REFRESH:

            return {
                ...state,
                datasets: action.datasets,
            };

        // Action to change loading state of UI
        case DatasetActionTypes.DATASETS_LOADING:
            return {
                ...state,
                loading: action.loading,
            };

        // Cases to change dataset container mode
        case DatasetActionTypes.DATASET_CREATE_MODE:
        case DatasetActionTypes.DATASET_INSPECT_MODE:
        case DatasetActionTypes.DATASET_CARDS_MODE:
            return {
                ...state,
                mode: action.mode,
                targetID: action.targetID ? action.targetID : null,
            };

        default:
            return state;
    }
};

export default DatasetReducer;
