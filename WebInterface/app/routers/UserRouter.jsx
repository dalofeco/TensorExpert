import React, {Component} from "react";
import {
    BrowserRouter as Router, Redirect,
    Route, Switch
} from "react-router-dom";

import AuthPage from "../containers/AuthPage";
import DatasetsContainer from "../components/DatasetCards";
import ModelsContainer from "../containers/ModelCards";
import Navbar from "../containers/Navbar";
import NavSidebar from "../containers/NavSidebar";
import Dashboard from "../containers/Dashboard";
import {Sidebar} from "semantic-ui-react";
import {Segment} from "semantic-ui-react";

class GuestRouter extends Component {

    // Code runs when component mounts
    componentDidMount = () => {

    };

    // Rendering method called by state change
    render = () => {

        return (
            <Router>
                <div>
                    <Navbar/>
                    <NavSidebar/>
                    <Sidebar.Pushable style={{minHeight: '100vh'}}>
                        <Sidebar.Pusher>
                            <Segment>
                                <div style={{top: '6em', overflowY: 'hidden'}}>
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

                                        <Route exact path="/datasets"
                                               component={DatasetsContainer}
                                        />

                                        <Route exact path="/login"
                                               component={Dashboard}
                                        />

                                    </Switch>
                                </div>
                            </Segment>
                        </Sidebar.Pusher>
                    </Sidebar.Pushable>
                </div>
            </Router>
        );
    };
}

// Define required properties for rendering app router
GuestRouter.propTypes = {};

export default GuestRouter;
