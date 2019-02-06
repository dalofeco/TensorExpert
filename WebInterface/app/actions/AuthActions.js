/*
    AuthActions.js

    Defines state altering and thunk actions for external communications related to authentication.

 */

import {AuthActionTypes, UIActionTypes} from '../constants/ActionTypes';
import {DisplayErrorAction} from "./UIActions";
import {getCookie} from "./cookie";


// Attempts to load cookie to check if logged in
export const AuthTokenAction = () => {

    return (dispatch) => {
        const cookie = getCookie('client-id') && getCookie('auth-token');
        if (cookie) {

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
                if (!response.ok) {
                    console.log(response);
                    throw Error(response.statusText);
                }

                return response.json();

            // Parse the response and check if authenticated
            }).then((response) => {

                // Parse JSON response into expected values
                const {auth} = response;

                // If auth is true
                if (auth) {
                    // Authenticated
                    dispatch(AuthStateChange(true));
                } else {
                    // Not authenticated
                    dispatch(AuthStateChange(false));
                }
            })

            // Catch errors with global error display action
                .catch((msg) => {
                    console.log(msg);

                    // And display error message
                    dispatch(DisplayErrorAction(true, msg));

                    // Dispatch loading action to stop loading
                }).finally(() => dispatch(AuthLoadingAction(false)));

        // No cookie available
        } else {
            // Set as unauthenticated
            dispatch(AuthStateChange(false))
        }

    };
};

// Login 'thunk' Action
export const LoginAction = (credentials, history) => {

    return (dispatch) => {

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
            if (!response.ok) {
                console.log(response);
                throw Error(response.statusText);
            }

            return response.json();


            // Parse the response and redirect if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {redirect_url: redirectURL} = response;
            console.log(response);

            // If url is specified
            if (redirectURL) {

                // Login true
                dispatch(AuthStateChange(true));
                history.push(redirectURL)
            }
        })

        // Catch errors with global error display action
            .catch((msg) => {
                console.log(msg);

                // And display error message
                dispatch(DisplayErrorAction(true, msg));

                throw Error(msg);

                // Dispatch loading action to stop loading
            }).then(() => dispatch(AuthLoadingAction(false)));

    }
};

// Logout 'thunk' Action
export const LogoutAction = (history) => {

    return (dispatch) => {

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
            if (!response.ok) {
                console.log(response);
                throw Error(response.statusText);
            }

            return response.json();


            // Parse the response and redirect if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {redirect_url: redirectURL} = response;
            console.log(response);

            // If url is specified
            if (redirectURL) {

                // Logout true
                dispatch(AuthStateChange(false));
                history.push(redirectURL)
            }
        })

        // Catch errors with global error display action
            .catch((msg) => {
                console.log(msg);

                // And display error message
                dispatch(DisplayErrorAction(true, msg));

                throw Error(msg);

                // Dispatch loading action to stop loading
            }).then(() => dispatch(AuthLoadingAction(false)));
    }
};


// Register 'thunk' Action
export const RegisterAction = (userData, history) => {

    return (dispatch) => {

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
            if (!response.ok) {
                console.log(response);
                throw Error(response.statusText);
            }

            return response.json();


            // Parse the response and redirect if needed
        }).then((response) => {

            // Parse JSON response into expected values
            const {redirect_url: redirectURL} = response;

            // If url is specified
            if (redirectURL) {

                // Logout true
                dispatch(AuthStateChange(false));
                history.push(redirectURL)
            }
        })

        // Catch errors with global error display action
            .catch((msg) => {
                console.log(msg);

                // And display error message
                dispatch(DisplayErrorAction(true, msg));

                throw Error(msg);

                // Dispatch loading action to stop loading
            }).finally(() => dispatch(AuthLoadingAction(false)));

    }
};


export const AuthStateChange = (authenticated) => {
    return {
        type: AuthActionTypes.AUTH_CHANGE,
        auth: authenticated,
    };
};


// Changes the loading status of the authentication process
export const AuthLoadingAction = (loading) => {
    return {
        type: AuthActionTypes.AUTH_LOADING,
        loading: loading,
    };
};

