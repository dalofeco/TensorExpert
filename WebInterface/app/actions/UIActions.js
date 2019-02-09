/*
    UIActions.js

    Defines state altering actions related to global UI.

 */

import { UIActionTypes } from '../constants/ActionTypes';

export const ShowSidebarAction = (visible) => {
    return {
        type: UIActionTypes.SHOW_SIDEBAR,
        sidebar: {
            visible
        }
    };
};


export const DisplayErrorAction = (message, greenLabel=null, greenAction=null, redAction=null, redLabel=null) => {
    return {
        type: UIActionTypes.DISPLAY_ERROR,
        error: {
            occurred: true,
            message: message.toString(),
            greenAction,
            greenLabel,
            redAction,
            redLabel,
        }
    };
};

export const ClearErrorAction = () => {
    return {
        type: UIActionTypes.CLEAR_ERROR,
    }
};
