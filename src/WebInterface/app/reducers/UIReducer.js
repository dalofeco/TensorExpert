/*
    UIReducer.js

    Defines the reducer for global UI related actions.

 */

import { UIActionTypes } from "../constants/ActionTypes";
import { UIState } from "../constants/States";


// Reducers for UI related state
const UIReducer = (state = UIState(), action) => {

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
                    occurred: true,
                    message: action.error.message,
                    greenAction: action.error.greenAction,
                    greenLabel: action.error.greenLabel,
                    redAction: action.error.redAction,
                    redLabel: action.error.redLabel,
                }
            };

        // Global UI function to clear error message
        case UIActionTypes.CLEAR_ERROR:
            return {
                ...state,
                error: {
                    occurred: false,
                    message: null,
                    greenAction: null,
                    greenLabel: null,
                    redAction: null,
                    redLabel: null,
                }
            };

        default:
            return state;
    }
};

export default UIReducer;
