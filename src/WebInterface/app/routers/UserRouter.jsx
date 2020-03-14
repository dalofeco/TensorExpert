import React, {Component} from "react";
import {
    BrowserRouter as Router, Redirect,
    Route, Switch
} from "react-router-dom";
import { Segment, Sidebar } from "semantic-ui-react";
import { connect } from "react-redux";

import AuthPage from "../containers/AuthPage";
import DatasetsContainer from "../containers/DatasetsContainer";
import ModelsContainer from "../containers/ModelsContainer";
import TrainersContainer from "../containers/TrainersContainer";
import Navbar from "../containers/Navbar";
import NavSidebar from "../containers/NavSidebar";
import Dashboard from "../containers/Dashboard";
import ErrorModal from "../containers/ErrorModal";

class UserRouter extends Component {

    // Code runs when component mounts
    // componentDidMount = () => {
    //
    // };

    // Rendering method called by state change
    render = () => {

        return (
            <Router>
                <div>
                    <Navbar/>
                    <NavSidebar/>
                    <Sidebar.Pushable
                        style={{ marginTop: '6em', marginLeft: '6em'}}>
                        <Sidebar.Pusher>
                            <Switch>

                                <Route exact path="/dashboard"
                                       component={Dashboard}
                                />

                                <Route exact path="/models"
                                       component={ModelsContainer}
                                />

                                <Route exact path="/trainers"
                                       component={TrainersContainer}
                                />

                                <Route exact path="/datasets"
                                       component={DatasetsContainer}
                                />

                                <Route exact path="/logout"
                                       render={() => (<AuthPage logout/>)}
                                />

                                <Redirect to="/dashboard" from="/" />
                                <Redirect to="/dashboard" from="/login"/>

                            </Switch>
                        </Sidebar.Pusher>
                    </Sidebar.Pushable>
                    <ErrorModal/>
                </div>
            </Router>
        );
    };
}

// Define required properties for rendering app router
UserRouter.propTypes = {};

// Maps the AuthPage's state to properties
const mapStateToProps = state => {
    return {
        "authenticated": state.auth.authenticated,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {}
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(UserRouter);
