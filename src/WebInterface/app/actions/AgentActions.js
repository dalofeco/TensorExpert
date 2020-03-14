
/*
    AgentActions.js

    Defines state altering and thunk actions for external communications related to agents.

 */

import { AgentActionTypes } from '../constants/ActionTypes'

export const FetchStatusAction = () => {

    return (dispatch) => new Promise((resolve, reject) => {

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

            // No error message? update status
            if (!status.error) dispatch(StatusChangeAction(status));

            // display error message
            else throw Error(status.error);

        }).catch((err) => {
            dispatch(StatusLoadingAction(false));
            reject(err);
        });
    });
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
        loading,
    }
};
