import React, {Component} from "react";
import {
    BrowserRouter as Router, Redirect,
    Route, Switch
} from "react-router-dom";

import AuthPage from "../containers/AuthPage";
import ModelsContainer from "../containers/ModelsContainer";

class GuestRouter extends Component {

    // Code runs when component mounts
    componentDidMount = () => {

    };

    // Rendering method called by state change
    render = () => {

        return (
            <Router>
                <div style={{top: '6em', overflowY: 'hidden'}}>

                    <Switch>
                        <Route exact path="/"
                               component={AuthPage}
                        />

                        <Route exact path="/login"
                               component={AuthPage}
                        />

                        <Route exact path="/about"
                               component={ModelsContainer}
                        />

                        <Redirect to='/login'/>

                    </Switch>
                </div>
            </Router>
        );
    };
}

// Define required properties for rendering app router
GuestRouter.propTypes = {};

export default GuestRouter;
