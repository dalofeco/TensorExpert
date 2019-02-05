/*
    ModelReducer.js

    Defines the reducer for model related actions.

 */

import { ModelActionTypes } from "../constants/ActionTypes";
import { ModelState } from "../constants/States";

const ModelReducer = (state = ModelState(), action) => {

    switch (action.type) {

        // Authenticated state change action
        case ModelActionTypes.MODELS_REFRESH:

            return {
                ...state,
                models: action.models,
            };

        // Action to change loading state of UI
        case ModelActionTypes.MODELS_LOADING:
            return {
                ...state,
                loading: action.loading,
            };


        // Cases to change dataset container mode
        case ModelActionTypes.MODEL_CREATE_MODE:
        case ModelActionTypes.MODEL_INSPECT_MODE:
        case ModelActionTypes.MODEL_CARDS_MODE:
            return {
                ...state,
                mode: action.mode,
                targetID: action.targetID ? action.targetID : null,
            };

        default:
            return state;
    }
};

export default ModelReducer;
