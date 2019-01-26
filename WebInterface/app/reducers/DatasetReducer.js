import {DatasetActionTypes} from "../constants/ActionTypes";

const initialState = {
    details: {},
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

        default:
            return state;
    }
};

export default DatasetReducer;
