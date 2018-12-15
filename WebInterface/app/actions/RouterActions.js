import { RouterActionTypes } from '../constants/ActionTypes';


export const RouterNavigateAction = (location) => {
    return {
        type: RouterActionTypes.ROUTER_NAVIGATE,
        location: location,
    };
};




