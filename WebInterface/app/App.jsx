import React from "react";
import {render} from "react-dom";
import {applyMiddleware, combineReducers, createStore, compose} from "redux";
import {Provider} from "react-redux";
import thunk from 'redux-thunk';

import AppRouter from "./routers/AppRouter";
import RouterReducer from "./reducers/RouterReducer";
import AuthReducer from "./reducers/AuthReducer";
import UIReducer from "./reducers/UIReducer";

import {Segment, Sidebar} from "semantic-ui-react";
import Navbar from "./containers/Navbar";

import './semantic/semantic.less';
import Footer from "./components/Footer";


// Define the store with combined reducers, and thunk + redux devtools chrome ext plugin as middleware
const store = createStore(
    combineReducers({
        auth: AuthReducer,
        ui: UIReducer,
        routing: RouterReducer
    }), /* Initial State Param */
    compose(
        applyMiddleware(thunk), window.devToolsExtension ? window.devToolsExtension() : f => f
    )
);


// Render the AppRouter with store onto root element
render(
    <Provider store={store}>
        <div>
            <Navbar />
            <Sidebar.Pushable style={{minHeight: '100vh'}}>

                <Sidebar.Pusher>
                    <Segment>

                        <AppRouter/>
                        {/*<Footer/>*/}

                    </Segment>
                </Sidebar.Pusher>
            </Sidebar.Pushable>

        </div>

    </Provider>,
    document.getElementById("root")
);
