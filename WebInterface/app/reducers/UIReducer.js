import {AuthActionTypes, UIActionTypes} from "../constants/ActionTypes";

const initialState = {
    sidebar: {
        visible: true,
    },
    loading: false,
};

// Reducers for UI related state
const UIReducer = (state = initialState, action) => {

    switch (action.type) {

        // Action to update the visibility of sidebar
        case UIActionTypes.SHOW_SIDEBAR:
            return {
                ...state,
                sidebar: {
                    visible: action.sidebar.visible ? action.sidebar.visible : !state.sidebar.visible
                },

            };

        // Global UI function to display error messages
        case UIActionTypes.DISPLAY_ERROR:
            return {
                ...state,
                error: {
                    display: action.error.display,
                    errMsg: action.error.errMsg,
                }
            };

        default:
            return state;
    }
}

export default UIReducer;