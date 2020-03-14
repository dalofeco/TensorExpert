/*
    TrainerReducer.js

    Defines the reducer for trainer related actions.

 */

import { TrainerActionTypes } from "../constants/ActionTypes";
import { TrainerState } from "../constants/States";

const TrainerReducer = (state = TrainerState(), action) => {

    switch (action.type) {

        // Authenticated state change action
        case TrainerActionTypes.TRAINERS_REFRESH:

            return {
                ...state,
                trainers: action.trainers,
                loading: false,
            };

        // Action to change loading state of UI
        case TrainerActionTypes.TRAINERS_LOADING:
            return {
                ...state,
                loading: action.loading,
            };

        // Action after created a modelDetails
        case TrainerActionTypes.TRAINER_CREATE:
            return {
                ...state,
                loading: false,
            };

        // Action after updating model
        case TrainerActionTypes.TRAINER_UPDATE:
            return {
                ...state,
                loading: false,
            };

        // Action after starting trainer
        case TrainerActionTypes.TRAINER_START:
            return {
                ...state,
                loading: false,
            };

        // Action after deleting models
        case TrainerActionTypes.TRAINERS_DELETE:
            return {
                ...state,
                loading: false,
            };

        // Cases to change dataset container mode
        case TrainerActionTypes.TRAINER_CREATE_MODE:
        case TrainerActionTypes.TRAINER_INSPECT_MODE:
        case TrainerActionTypes.TRAINER_CARDS_MODE:
        case TrainerActionTypes.TRAINER_TRAIN_MODE:
            return {
                ...state,
                mode: action.mode,
                targetID: action.targetID ? action.targetID : null,
            };

        default:
            return state;
    }
};

export default TrainerReducer;
