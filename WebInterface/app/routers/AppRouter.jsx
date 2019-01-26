import React, {Component} from "react";
import {connect} from "react-redux";

import GuestRouter from "./GuestRouter";
import UserRouter from "./UserRouter";
import LoadingPage from "../components/LoadingPage";

import { LoadCookieAction } from "../actions/AuthActions"


class AppRouter extends Component {

    // Code runs when component mounts
    componentDidMount = () => {

        // Get function to fetch cookie
        const { dispatchCookieFetch } = this.props;

        // Attempt to authenticate via cookie
        dispatchCookieFetch();
    };

    // Rendering method called by state change
    render = () => {

        const { authenticated } = this.props;

        // If authenticated render user router
        if (authenticated === true) {
            return <UserRouter />

        // If unauthenticated render guest router
        } else if (authenticated === false) {
            return <GuestRouter />

        // If not authentication must be loading
        } else if (authenticated === null) {
            return <LoadingPage />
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
const mapDispatchToProps = dispatch => {
    return {
        dispatchCookieFetch: () => dispatch(LoadCookieAction()),
    }
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(AppRouter);
