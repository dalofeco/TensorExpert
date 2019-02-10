/*
    AgentReducer.js

    Defines the reducer for agent related actions.

 */

import { AgentActionTypes } from "../constants/ActionTypes";
import { AgentState } from "../constants/States";


// Reducers for Agent related state
const AgentReducer = (state = AgentState(), action) => {

    switch (action.type) {

        // Log in action
        case AgentActionTypes.STATUS_CHANGE:

            return {
                ...state,
                status: action.status,
                loading: false,
            };

        // Log in action
        case AgentActionTypes.STATUS_LOADING:

            return {
                ...state,
                loading: action.loading,
            };

        default:
            return state;
    }
}

export default AgentReducer;
