// Define the store with combined reducers, and thunk + redux devtools chrome ext plugin as middleware
import {applyMiddleware, combineReducers, compose, createStore} from "redux";
import AuthReducer from "../reducers/AuthReducer";
import UIReducer from "../reducers/UIReducer";
import RouterReducer from "../reducers/RouterReducer";
import DatasetReducer from "../reducers/DatasetReducer";
import thunk from "redux-thunk";

export default () => createStore(
    combineReducers({
        auth: AuthReducer,
        ui: UIReducer,
        dataset: DatasetReducer,
        routing: RouterReducer,
    }), /* Initial State Param */
    compose(
        applyMiddleware(thunk), window.devToolsExtension ? window.devToolsExtension() : f => f
    )
);
