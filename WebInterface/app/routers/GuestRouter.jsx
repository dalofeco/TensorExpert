import React, {Component} from "react";
import { connect } from "react-redux";

import {
    BrowserRouter as Router, Redirect,
    Route, Switch
} from "react-router-dom";

import {Sidebar, Segment} from "semantic-ui-react";

import AuthPage from "../containers/AuthPage";
import Navbar from "../containers/Navbar";
import NavSidebar from "../containers/NavSidebar";
import ModelsContainer from "../containers/ModelsContainer";
import ErrorModal from "../containers/ErrorModal";


class GuestRouter extends Component {

    // Code runs when component mounts
    componentDidMount = () => {

    };

    // Rendering method called by state change
    render = () => {

        const {authenticated} = this.props;

        return (
            <Router>
                <div>
                    <Navbar/>
                    <NavSidebar/>
                    <Sidebar.Pushable
                        style={{minHeight: '100vh', marginTop: '6em', marginLeft: '6em', marginRight: '6em'}}>
                        <Sidebar.Pusher>
                            <Switch>

                                <Route exact path="/login"
                                       component={AuthPage}
                                />

                                <Route exact path="/register"
                                       render={() => (<AuthPage register/>)}
                                />

                                <Route exact path="/about"
                                       component={ModelsContainer}
                                />

                                <Redirect to="/login" from="*"/>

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
