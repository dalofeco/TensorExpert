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


export const DisplayErrorAction = (display, errMsg) => {
    return {
        type: UIActionTypes.DISPLAY_ERROR,
        error: {
            display: display,
            msg: errMsg
        }
    };
};
