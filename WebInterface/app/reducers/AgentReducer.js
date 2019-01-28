import { AgentActionTypes } from "../constants/ActionTypes";

const initialState = {
    status: {
        GDAX: {
            status: 'Disconnected',
            active: false,
        },
        BINANCE: {
            status: 'Disconnected',
            active: false,
        },
        COINDESK: {
            status: 'Disconnected',
            active: false,
        },
        CCN: {
            status: 'Disconnected',
            active: false,
        },
        COINTELEGRAPH: {
            status: 'Disconnected',
            active: false,
        },
        BTCWIRES: {
            status: 'Disconnected',
            active: false,
        },
    },
    loading: false
};

// Reducers for Agent related state
const AgentReducer = (state = initialState, action) => {

    switch (action.type) {

        // Log in action
        case AgentActionTypes.STATUS_CHANGE:

            return {
                ...state,
                status: action.status,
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
