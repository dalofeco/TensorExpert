/*
    TrainerActions.js

    Defines state altering and thunk actions for external communications related to trainers.

 */

import { TrainerActionTypes } from '../constants/ActionTypes';
import { DisplayErrorAction } from "./UIActions";

export const TrainersLoadingAction = (loading) => {
    return {
        type: TrainerActionTypes.TRAINERS_LOADING,
        loading: loading,
    }
};

export const TrainersRefreshAction = (trainers) => {
    return {
        type: TrainerActionTypes.TRAINERS_REFRESH,
    }
};

export const TrainersRefresh = () => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Set loading mode
        dispatch(TrainersLoadingAction(true));

        // Define request options
        const url = "/data/trainers";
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
        }).then((trainers) => {

            // If url is specified
            if (trainers) {

                // Successfully refreshed
                dispatch(TrainersRefreshAction(trainers));
                resolve();

            } else reject();

        // Catch errors with global error display action
        }).catch((msg) => {
            // Dispatch loading action to stop loading
            dispatch(TrainersLoadingAction(false));
            // Reject with err msg
            reject(msg)
        })
    })
};
