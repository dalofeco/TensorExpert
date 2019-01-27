import React, { Component } from 'react';
import { Grid, Header, Image } from "semantic-ui-react";

import { connect } from 'react-redux';
import { Redirect } from 'react-router-dom';
import PropTypes from "prop-types";

import { LoginAction } from "../actions/AuthActions";

import LoginForm from '../components/LoginForm';
import LoadingPage from "../components/LoadingPage";

//
// Defines AuthPage container containing the entire authentication page
//
class AuthPage extends Component {

    // Initialize default state
    state = {
        'loginFailed': false,
        'username': "",
        'password': "",
        'loading': false,
    };

    // Define login failed message
    loginFailedMessage = "Invalid credentials!";
    defaultMessage = "Enter your username and password:";

    // Form submit button handler
    onFormSubmit = (e) => {

        // Prevent default actions on event
        e.preventDefault();

        // Get value of credentials
        const credentials = {
            username: this.state.username,
            password: this.state.password,
        };

        // Assume login fails for messages on next render
        this.state.loginFailed = true;

        // Call dispatcher method for handling login
        this.props.dispatchLogin(credentials);

    };

    // On input fields change update local state
    onFormChange = (e) => {
        this.setState({[e.target.name]: e.target.value});
    };

    // Renders the container
    render() {

        // Check if logout mode
        const { logout } = this.props;

        if (logout) {
            const {dispatchLogout} = this.props;
            dispatchLogout();

            return (
                <LoadingPage/>
            )
        } else {
            return (
                this.props.authenticated ?
                    <Redirect to={{
                        pathname: "/",
                        state: {from: "/login"}
                    }}/>
                    :
                    <div className='login-form'>

                        <style>{`
                        body > div,
                        body > div > div,
                        body > div > div > div.login-form {
                            height: 100%;
                        }
                    `}</style>

                        <Grid textAlign='center' style={{height: '100%'}} verticalAlign='middle'>
                            <Grid.Column style={{maxWidth: 450}}>
                                <Header as='h2' color='teal' textAlign='center'>
                                    <Image src='/img/logo.png'/> Log-in to your account
                                </Header>
                                <LoginForm id='LoginForm'
                                           title="Log In"
                                           message={this.state.loginFailed ? this.loginFailedMessage : this.defaultMessage}
                                           onSubmit={this.onFormSubmit}
                                           onChange={this.onFormChange}
                                           loading={this.props.loading}
                                />
                            </Grid.Column>
                        </Grid>
                    </div>
            );
        }
    }
}


// Define properties that MUST be passed in
AuthPage.propTypes = {
    // Is user authenticated?
    authenticated: PropTypes.bool.isRequired,
    loading: PropTypes.bool.isRequired,
    mode: PropTypes.string,
};


// Maps the AuthPage's state to properties
const mapStateToProps = state => {
    return {
        "authenticated": state.auth.authenticated,
        "loading": state.auth.loading,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {
        dispatchLogin: (credentials) => dispatch(LoginAction(credentials)),
    }
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(AuthPage);
