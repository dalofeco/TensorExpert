import React from "react";
import PropTypes from "prop-types";
import {Segment, Form, Message, Button, Checkbox, Container, Grid, Header, Image } from "semantic-ui-react";
import {Link} from "react-router-dom";

/*
 * Define simple function based LoginForm component
 */
const LoginForm = ({username, password, title, message, onChange, onSubmit, loading}) => {
    return (
        <div className='login-form' style={{marginTop: '3em'}}>
            <Grid textAlign='center' style={{height: '100%'}} verticalAlign='middle'>
                <Grid.Column style={{maxWidth: 450}}>

                    <Header as='h2'>{title}</Header>
                    <Form size='large' loading={loading} onSubmit={onSubmit}>
                        <Segment stacked>

                            <Form.Input
                                fluid icon='user' iconPosition='left'
                                label="Username" placeholder="Username" name="username"
                                type="text"
                                onChange={onChange}
                                value={username}
                            />

                            <Form.Input
                                fluid icon='lock' iconPosition='left'
                                label="Password" placeholder="Password" name="password"
                                type="password"
                                onChange={onChange}
                                value={password}
                            />
                            <Form.Input>
                                <Checkbox label="Remember Me" type="checkbox" name="remember"/>
                            </Form.Input>
                            <Form.Button fluid color='teal' size='large' type='submit'> Log In </Form.Button>
                        </Segment>
                    </Form>
                    <Message>
                        New to us? <Link to='/register'>Register</Link>
                    </Message>
                </Grid.Column>
            </Grid>

        </div>

    );
};

// Define properties that MUST be passed in
LoginForm.propTypes = {
    onSubmit: PropTypes.func.isRequired,
    title: PropTypes.string.isRequired,
    message: PropTypes.string.isRequired,
    loading: PropTypes.bool.isRequired,
};

export default LoginForm;
