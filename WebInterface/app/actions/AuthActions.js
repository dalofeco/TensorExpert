/*
    AuthActions.js

    Defines state altering and thunk actions for external communications related to authentication.

 */

import { AuthActionTypes } from '../constants/ActionTypes';
import {getCookie} from "./cookie";
import {DatasetsLoadingAction} from "./DatasetActions";


export const AuthStateChange = (authenticated) => {
    return {
        type: AuthActionTypes.AUTH_CHANGE,
        auth: authenticated,
        loading: false,
    };
};


// Changes the loading status of the authentication process
export const AuthLoadingAction = (loading) => {
    return {
        type: AuthActionTypes.AUTH_LOADING,
        loading: loading,
    };
};


// Attempts to load cookie to check if logged in
export const AuthTokenAction = () => {

    // Promise wrapper
    return (dispatch) => new Promise((resolve, reject) => {

        const cookie = getCookie('client-id') && getCookie('auth-token');
        if (cookie) {

            // Set loading state
            dispatch(AuthLoadingAction(true));

            // Define request options
            const url = "/auth";
            const options = {
                method: "GET",
                credentials: 'same-origin',
                mode: 'same-origin',
                referrer: "no-referrer",
            };

            fetch(url, options).then((response) => {

                // If error in response, throw with msg for handler
                if (!response.ok) throw Error(response.statusText);

                return response.json();

            // Parse the response and check if authenticated
            }).then((response) => {

                // Parse JSON response into expected values
                const {auth, error} = response;

                // If auth is true
                if (auth) {
                    // Authenticated
                    dispatch(AuthStateChange(true));
                    resolve();

                // Error specified
                } else if (error) throw Error(error);

                // Simply not authenticated
                else {
                    // Not authenticated
                    dispatch(AuthStateChange(false));
                    resolve();
                }
            // Catch errors by rejecting promise and stopping loading
            }).catch((msg) => {
                dispatch(AuthLoadingAction(false));
                reject(msg);
            });

        // No cookie available
        } else {
            // Set as unauthenticated
            dispatch(AuthStateChange(false))
        }

    });
};

// Login 'thunk' Action
export const LoginAction = (credentials) => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(AuthLoadingAction(true));

        // Define request options
        const url = "/login";
        const options = {
            method: "POST",
            body: JSON.stringify(credentials),
            credentials: 'same-origin',
            mode: 'same-origin',
            referrer: "no-referrer",
            redirect: "follow",
            headers: {
                "Content-Type": "application/json"
            },
        };

        // Fetch url and handle response
        fetch(url, options).then((response) => {

            // If error in response, throw with msg for handler
            if (!response.ok) throw Error(response.statusText);

            return response.json();


            // Parse the response and redirect if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {redirect_url: redirectURL, error} = response;

            // If url is specified
            if (redirectURL) {

                // Login true
                dispatch(AuthStateChange(true));
                resolve(redirectURL)

            } else if (error) throw Error(error);

        // Catch errors by rejecting promise and stopping loading
        }).catch((msg) => {
            dispatch(AuthLoadingAction(false));
            reject(msg);
        });
    })
};

// Logout 'thunk' Action
export const LogoutAction = () => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(AuthLoadingAction(true));

        // Define request options
        const url = "/logout";
        const options = {
            method: "GET",
            credentials: 'same-origin',
            mode: 'same-origin',
            referrer: "no-referrer",
        };

        // Fetch url and handle response
        fetch(url, options).then((response) => {

            // If error in response, throw with msg for handler
            if (!response.ok) throw Error(response.statusText)

            return response.json();


            // Parse the response and redirect if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {redirect_url: redirectURL, error} = response;

            // If url is specified
            if (redirectURL) {

                // Logout true
                dispatch(AuthStateChange(false));
                resolve(redirectURL)
            } else if (error) throw Error(error);

        // Catch errors by rejecting promise and stopping loading
        }).catch((msg) => {
            dispatch(AuthLoadingAction(false));
            reject(msg);
        });
    });
};


// Register 'thunk' Action
export const RegisterAction = (userData) => {

    return (dispatch) => new Promise((resolve, reject) => {

        // Show loading animation
        dispatch(AuthLoadingAction(true));

        // Define request options
        const url = "/register";
        const options = {
            method: "POST",
            body: JSON.stringify(userData),
            credentials: 'same-origin',
            mode: 'same-origin',
            referrer: "no-referrer",
            redirect: "follow",
            headers: {
                "Content-Type": "application/json"
            },
        };

        // Fetch url and handle response
        fetch(url, options).then((response) => {

            // If error in response, throw with msg for handler
            if (!response.ok) throw Error(response.statusText);

            return response.json();

            // Parse the response and redirect if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {redirect_url: redirectURL, error} = response;

            // If url is specified
            if (redirectURL) {

                // Logout true
                dispatch(AuthStateChange(false));
                resolve(redirectURL);

            } else if (error) throw Error(error);

        // Catch errors by rejecting promise and stopping loading
        }).catch((msg) => {
            dispatch(AuthLoadingAction(false));
            reject(msg);
        });
    });
};
