import {DatasetActionTypes} from "../constants/ActionTypes";

const initialState = {
    datasets: [],
    dataset: null,
    loading: false,
};

const DatasetReducer = (state = initialState, action) => {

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

        // Action to change loading state of UI
        case DatasetActionTypes.DATASET_SELECT:
            return {
                ...state,
                dataset: action.dataset,
            };

        default:
            return state;
    }
};

export default DatasetReducer;
