import React, {Component} from "react";
import {connect} from "react-redux";

import GuestRouter from "./GuestRouter";
import UserRouter from "./UserRouter";
import Loading from "../components/Loading";

import {AuthTokenAction} from "../actions/AuthActions"
import {DisplayErrorAction} from "../actions/UIActions";


class AppRouter extends Component {

    // Code runs when component mounts
    componentDidMount = () => {

        // Get function to fetch cookie
        const {dispatchAuthTokenAuth, dispatchError, authenticated} = this.props;

        // Attempt to authenticate via cookie if not authenticated
        if (!authenticated)
            dispatchAuthTokenAuth().catch((msg) => dispatchError(msg));
    };

    // Rendering method called by state change
    render = () => {

        const {authenticated} = this.props;

        // If authenticated render user router
        if (authenticated === true) {
            return <UserRouter/>

            // If unauthenticated render guest router
        } else if (authenticated === false) {
            return <GuestRouter/>

            // If not authentication must be loading
        } else if (authenticated === null) {
            return <Loading/>
        }
    };
}

// Define required properties for rendering app router
AppRouter.propTypes = {};

// Maps the AuthPage's state to properties
const mapStateToProps = state => {
    return {
        "authenticated": state.auth.authenticated,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
    dispatchAuthTokenAuth: AuthTokenAction,
    dispatchError: DisplayErrorAction
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(AppRouter);
