import {AuthActionTypes} from "../constants/ActionTypes";

const initialState = {
    authenticated: false,
    loading: false,
};

const AuthReducer = (state = initialState, action) => {

    switch (action.type) {

        // Authenticated state change action
        case AuthActionTypes.AUTH_CHANGE:

            return {
                ...state,
                authenticated: action.auth,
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