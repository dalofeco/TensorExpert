import React, {Component} from "react";
import {
    BrowserRouter as Router, Redirect,
    Route, Switch
} from "react-router-dom";

import AuthPage from "../containers/AuthPage";
import ModelsContainer from "../containers/ModelCards";
import Navbar from "../containers/Navbar";
import NavSidebar from "../containers/NavSidebar";
import { Sidebar, Segment } from "semantic-ui-react";
import {LoadCookieAction} from "../actions/AuthActions";
import { connect } from "react-redux";

class GuestRouter extends Component {

    // Code runs when component mounts
    componentDidMount = () => {

    };

    // Rendering method called by state change
    render = () => {

    const { authenticated } = this.props;

        return (
            <Router>
                <div style={{top: '6em', overflowY: 'hidden'}}>
                    <Navbar/>
                    <NavSidebar/>
                    <Sidebar.Pushable style={{minHeight: '100vh'}}>
                        <Sidebar.Pusher>
                            <Segment>
                                <div style={{top: '6em', overflowY: 'hidden'}}>
                                    <Switch>

                                        <Route exact path="/login"
                                               component={AuthPage}
                                        />

                                        <Route exact path="/about"
                                               component={ModelsContainer}
                                        />

                                        <Redirect to="/login" from="*"/>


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
)(GuestRouter);
