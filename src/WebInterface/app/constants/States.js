/*
    states.js

    Defines all the initial states for the store reducers
    - AgentState
    - AuthState
    - DatasetState
    - ModelState
    - TrainerState
    - UIState
 */

import { DatasetsContainerModes, ModelsContainerModes, TrainersContainerModes } from '../constants/ContainerModes'

export const AgentState = () => ({
    loading: false,
    status: {
        GDAX: { status: 'Disconnected', active: false },
        BINANCE: { status: 'Disconnected', active: false },
        COINDESK:  { status: 'Disconnected', active: false },
        CCN:  { status: 'Disconnected', active: false },
        COINTELEGRAPH:  { status: 'Disconnected', active: false },
        BTCWIRES:  { status: 'Disconnected', active: false },
    },
});

export const AuthState = () => ({
    authenticated: null,
    loading: false,
});

export const DatasetState = () => ({
    datasets: {},
    loading: false,
    mode: DatasetsContainerModes.CARDS_MODE,
    target: null,
});

export const ModelState = () => ({
    models: {},
    loading: false,
    mode: ModelsContainerModes.CARDS_MODE,
    target: null,
});

export const TrainerState = () => ({
    trainers: {},
    loading: false,
    mode: TrainersContainerModes.CARDS_MODE,
    target: null,
});


export const UIState = () => ({
    loading: false,
    sidebar: { visible: true },
    error: {
        occurred: false,
        message: null,
        greenAction: null,
        greenLabel: null,
        redAction: null,
        redLabel: null,
    }
});


