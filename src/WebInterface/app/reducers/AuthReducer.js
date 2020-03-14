/*
    AuthReducer.js

    Defines the reducer for authentication related actions.

 */

import { AuthActionTypes } from "../constants/ActionTypes";
import { AuthState } from "../constants/States";

const AuthReducer = (state = AuthState(), action) => {

    switch (action.type) {

        // Authenticated state change action
        case AuthActionTypes.AUTH_CHANGE:

            return {
                ...state,
                authenticated: action.auth,
                loading: false,
            };

        // Action to change loading state of UI
        case AuthActionTypes.AUTH_LOADING:
            return {
                ...state,
                loading: action.loading,
            };

        default:
            return state;
    }
}

export default AuthReducer;
