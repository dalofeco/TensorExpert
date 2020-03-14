import React, {Component} from 'react';
import {Grid, Header, Image} from "semantic-ui-react";

import {connect} from 'react-redux';
import {Redirect, withRouter} from 'react-router-dom';
import PropTypes from "prop-types";

import {LoginAction, RegisterAction} from "../actions/AuthActions";

import LoginForm from '../components/LoginForm';
import RegisterForm from '../components/RegisterForm';
import Loading from "../components/Loading";
import {DisplayErrorAction} from "../actions/UIActions";

//
// Defines AuthPage container containing the entire authentication page
//
class AuthPage extends Component {

    // Initialize default state
    state = {
        loginFailed: false,
        registerRedirect: false,
        firstName: "",
        lastName: "",
        email: "",
        username: "",
        password: "",
    };

    // Define login failed message
    loginFailedMessage = "Invalid credentials!";
    defaultMessage = "Enter your username and password:";

    // Form submit button handler
    onLoginSubmit = (e) => {

        // Prevent default actions on event
        e.preventDefault();

        // Get value of credentials
        const credentials = {
            username: this.state.username,
            password: this.state.password,
        };

        // Assume login fails for messages on next render
        this.state.loginFailed = true;

        // Get history for redirect
        const { history, dispatchLogin, dispatchError } = this.props;

        // Call dispatcher method for handling login
        dispatchLogin(credentials)
            .then((redirectURL) => history.push(redirectURL))
            .catch((msg) => dispatchError(msg));

    };

    // Form submit button handler
    onRegisterSubmit = (e) => {

        // Prevent default actions on event
        e.preventDefault();

        // Get value of credentials
        const userData = {
            name: this.state.firstName,
            lastName: this.state.lastName,
            username: this.state.username,
            password: this.state.password,
            email: this.state.email,
        };

        // Get history for redirect
        const { dispatchRegister, dispatchError, history } = this.props;

        // Call dispatcher method for handling registration
        dispatchRegister(userData)
            .then((redirectURL) => history.push(redirectURL))
            .catch((msg) => dispatchError(msg));

    };

    // On input fields change update local state
    onFormChange = (e) => {
        this.setState({[e.target.name]: e.target.value});
    };

    // Renders the container
    render() {

        const {logout, register, loading} = this.props;

        // Check if logout page
        if (logout) {
            const {dispatchLogout} = this.props;
            dispatchLogout();

            return (
                <Loading loading={loading}/>
            )

            // Check if register page
        } else if (register) {
            const {loading} = this.props;

            return (
                <RegisterForm
                    id='RegisterForm'
                    title="Register"
                    message="I like the way you die; boy."
                    onSubmit={this.onRegisterSubmit}
                    onChange={this.onFormChange}
                    loading={loading}
                />
            )


            // Must be login page
        } else {
            return (
                this.props.authenticated ?
                    <Redirect to={{
                        pathname: "/",
                        state: {from: "/login"}
                    }}/>
                    :
                    <LoginForm id='LoginForm'
                               title="Log In"
                               message={this.state.loginFailed ? this.loginFailedMessage : this.defaultMessage}
                               onSubmit={this.onLoginSubmit}
                               onChange={this.onFormChange}
                               loading={this.props.loading}
                    />
                    );
        }
    }
}


// Define properties that MUST be passed in
AuthPage.propTypes = {
    // Is user authenticated?
    authenticated: PropTypes.bool.isRequired,
    loading: PropTypes.bool.isRequired,
    logout: PropTypes.string,
    register: PropTypes.string,
    history: PropTypes.object,
};


// Maps the AuthPage's state to properties
const mapStateToProps = state => {
    return {
        "authenticated": state.auth.authenticated,
        "loading": state.auth.loading,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
    dispatchLogin: LoginAction,
    dispatchRegister: RegisterAction,
    dispatchError: DisplayErrorAction,
};

export default withRouter(connect(
    mapStateToProps,
    mapDispatchToProps
)(AuthPage));
