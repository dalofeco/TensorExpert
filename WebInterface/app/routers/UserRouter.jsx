import React, {Component} from "react";
import {
    BrowserRouter as Router, Redirect,
    Route, Switch
} from "react-router-dom";
import { Segment, Sidebar } from "semantic-ui-react";
import { connect } from "react-redux";

import AuthPage from "../containers/AuthPage";
import DatasetsContainer from "../containers/DatasetsContainer";
import ModelsContainer from "../containers/ModelCards";
import Navbar from "../containers/Navbar";
import NavSidebar from "../containers/NavSidebar";
import Dashboard from "../containers/Dashboard";

import { LogoutAction } from "../actions/AuthActions";

class UserRouter extends Component {

    // Code runs when component mounts
    componentDidMount = () => {

    };

    // Rendering method called by state change
    render = () => {

        const { dispatchLogoutAction } = this.props;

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

                                        <Route exact path="/logout"
                                               component={() => (<AuthPage logout={true}/>)}
                                        />

                                        <Redirect to="/" from="/login"/>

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
UserRouter.propTypes = {};

// Maps the AuthPage's state to properties
const mapStateToProps = state => {
    return {
        "authenticated": state.auth.authenticated,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {
        dispatchLogoutAction: () => dispatch(LogoutAction())
    }
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(UserRouter);
