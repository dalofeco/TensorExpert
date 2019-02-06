
/*
    AgentActions.js

    Defines state altering and thunk actions for external communications related to agents.

 */

import { AgentActionTypes } from '../constants/ActionTypes'
import { DisplayErrorAction } from "./UIActions";

export const FetchStatusAction = () => {

    return (dispatch) => {

        dispatch(StatusLoadingAction(true));

        const url = '/agents/status';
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

        // Parse the response and redirect if needed
        }).then((status) => {

            dispatch(StatusChangeAction(status))

        }).catch((err) => { 
            console.log(err);

            // And display error message
            dispatch(DisplayErrorAction(true, err));

            // Dispatch loading action to stop loading
        }).finally(() => dispatch(StatusLoadingAction(false)));

    };
};


export const StatusChangeAction = (status) => {
    return {
        type: AgentActionTypes.STATUS_CHANGE,
        status,
    }
};

export const StatusLoadingAction = (loading) => {
    return {
        type: AgentActionTypes.STATUS_LOADING,
        status,
    }
};
