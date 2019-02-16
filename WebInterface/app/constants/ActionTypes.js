/*
    ActionTypes.js

    Defines all action types that dispatch state changes.

 */

// Actions for Agents
export const AgentActionTypes = {
    STATUS_CHANGE: 'STATUS_CHANGE',
    STATUS_LOADING: 'STATUS_LOADING',
};

// Actions for authentication purposes
export const AuthActionTypes = {
    AUTH_LOADING: 'AUTH_LOADING',
    AUTH_CHANGE: 'AUTH_CHANGE',
};

// Actions for Datasets
export const DatasetActionTypes = {
    DATASETS_REFRESH: 'DATASETS_REFRESH',
    DATASETS_LOADING: 'DATASETS_LOADING',
    DATASETS_DELETE: 'DATASETS_DELETE',
    DATASET_CREATE: 'DATASET_CREATE',
    DATASET_DATA_UPDATE: 'DATASET_DATA_UPDATE',
    DATASET_CREATE_MODE: 'DATASET_CREATE_MODE',
    DATASET_INSPECT_MODE: 'DATASET_INSPECT_MODE',
    DATASET_CARDS_MODE: 'DATASET_CARDS_MODE',
};

// Actions for Models
export const ModelActionTypes = {
    MODELS_REFRESH: 'MODELS_REFRESH',
    MODELS_LOADING: 'MODELS_LOADING',
    MODEL_CREATE_MODE: 'MODEL_CREATE_MODE',
    MODEL_INSPECT_MODE: 'MODEL_INSPECT_MODE',
    MODEL_CARDS_MODE: 'MODEL_CARDS_MODE',
    MODEL_CREATE: 'MODEL_CREATE',
    MODEL_DELETE: 'MODEL_DELETE',
    MODEL_UPDATE: 'MODEL_UPDATE',
};

// Actions for trainers
export const TrainerActionTypes = {
    TRAINERS_REFRESH: 'TRAINERS_REFRESH',
    TRAINERS_LOADING: 'TRAINERS_LOADING',
};

// Actions for UI state
export const UIActionTypes = {
    // Sidebar Visibility
    SHOW_SIDEBAR: 'SHOW_SIDEBAR',
    // Error
    DISPLAY_ERROR: 'DISPLAY_ERROR',
    CLEAR_ERROR: 'CLEAR_ERROR',
};


