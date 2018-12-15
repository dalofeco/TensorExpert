import { RouterActionTypes } from "../constants/ActionTypes";

const initialState = {
    location: "/",
    authenticated: false
};

// Reducers for UI related state
const RouterReducer = (state = initialState, action) => {

    switch (action.type) {

        // Log in action
        case RouterActionTypes.ROUTER_NAVIGATE:

            return {
                ...state,
                location: action.location,
            };

        default:
            return state;
    }
}

export default RouterReducer;