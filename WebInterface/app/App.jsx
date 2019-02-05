import React from "react";
import {render} from "react-dom";
import {Provider} from "react-redux";

import AppRouter from "./routers/AppRouter";


import generateStore from "./stores/store";

import './semantic/semantic.less';
import './styles/Global.scss';

// Get the store from stores.js
const store = generateStore();

// Render the AppRouter with store onto root element
render(
    <Provider store={store}>
        <AppRouter/>
    </Provider>,
    document.getElementById("root")
);
