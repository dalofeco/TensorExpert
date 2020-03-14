// Define the store with combined reducers, and thunk + redux devtools chrome ext plugin as middleware
import {applyMiddleware, combineReducers, compose, createStore} from "redux";
import AgentReducer from "../reducers/AgentReducer";
import AuthReducer from "../reducers/AuthReducer";
import DatasetReducer from "../reducers/DatasetReducer";
import ModelReducer from "../reducers/ModelReducer";
import UIReducer from "../reducers/UIReducer";
import TrainerReducer from "../reducers/TrainerReducer";
import thunk from "redux-thunk";

export default () => createStore(
    combineReducers({
        agents: AgentReducer,
        auth: AuthReducer,
        datasets: DatasetReducer,
        models: ModelReducer,
        trainers: TrainerReducer,
        ui: UIReducer,
    }), /* Initial State Param */
    compose(
        applyMiddleware(thunk), window.__REDUX_DEVTOOLS_EXTENSION__ ? window.__REDUX_DEVTOOLS_EXTENSION__() : f => f
    )
);
