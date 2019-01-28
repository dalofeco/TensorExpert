
// Actions for authentication purposes
export const AuthActionTypes = {
    AUTH_LOADING: 'AUTH_LOADING',
    AUTH_CHANGE: 'AUTH_CHANGE',
};


// Actions for UI state
export const UIActionTypes = {
    // Sidebar Visibility
    SHOW_SIDEBAR: 'SHOW_SIDEBAR',
    // Error
    DISPLAY_ERROR: 'DISPLAY_ERROR',
};


// Actions for Router
export const RouterActionTypes = {
    ROUTER_NAVIGATE: 'ROUTER_NAVIGATE',
};

// Actions for Datasets
export const DatasetActionTypes = {
    DATASETS_REFRESH: 'DATASETS_REFRESH',
    DATASETS_LOADING: 'DATASETS_LOADING',
    DATASET_SELECT: 'DATASET_SELECT'
};

// Actions for Agents
export const AgentActionTypes = {
    STATUS_CHANGE: 'STATUS_CHANGE',
    STATUS_LOADING: 'STATUS_LOADING',
};
