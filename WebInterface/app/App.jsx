import React from "react";
import {render} from "react-dom";
import {Provider} from "react-redux";
import thunk from "redux-thunk";
import {applyMiddleware, combineReducers, compose, createStore} from "redux";
import {Segment, Sidebar} from "semantic-ui-react";

import AppRouter from "./routers/AppRouter";

import AuthReducer from "./reducers/AuthReducer";
import UIReducer from "./reducers/UIReducer";
import DatasetReducer from "./reducers/DatasetReducer";
import RouterReducer from "./reducers/RouterReducer";

import Navbar from "./containers/Navbar";
import NavSidebar from "./containers/NavSidebar";


import './semantic/semantic.less';


// Get the store from stores.js
const store = createStore(
    combineReducers({
        auth: AuthReducer,
        ui: UIReducer,
        dataset: DatasetReducer,
        routing: RouterReducer,
    }), /* Initial State Param */
    compose(
        applyMiddleware(thunk), window.__REDUX_DEVTOOLS_EXTENSION__ ? window.__REDUX_DEVTOOLS_EXTENSION__() : f => f
    )
);

// Render the AppRouter with store onto root element
render(
    <Provider store={store}>
        <AppRouter/>
    </Provider>,
    document.getElementById("root")
);
