import React, {Component} from "react";
import {
    BrowserRouter as Router, Redirect,
    Route, Switch
} from "react-router-dom";

import AuthPage from "../containers/AuthPage";
import ModelsContainer from "../containers/ModelsContainer";
import NavSidebar from "../containers/NavSidebar";
import Dashboard from "../containers/Dashboard";

class GuestRouter extends Component {

    // Code runs when component mounts
    componentDidMount = () => {

    };

    // Rendering method called by state change
    render = () => {

        return (
            <Router>
                <div style={{top: '6em', overflowY: 'hidden'}}>

                    <NavSidebar/>
                    <Switch>
                        <Route exact path="/"
                               component={Dashboard}
                        />

                        <Route exact path="/dashboard"
                               component={Dashboard}
                        />

                        <Route exact path="/models"
                               component={ModelsContainer}
                        />

                    </Switch>
                </div>
            </Router>
        );
    };
}

// Define required properties for rendering app router
GuestRouter.propTypes = {};

export default GuestRouter;
