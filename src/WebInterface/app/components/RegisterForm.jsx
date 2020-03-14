import React from "react";
import PropTypes from "prop-types";
import {Button, Checkbox, Container, Divider, Form, Grid, Header, Image, Message, Segment} from "semantic-ui-react";
import {Link} from "react-router-dom";

import '../styles/RegisterForm.scss'

/*
 * Define simple function based LoginForm component
 */
const RegisterForm = ({title, message, onChange, onSubmit, loading}) => {
    return (
        <div className='register-form' style={{marginTop: '3em'}}>
            <Grid textAlign='center' style={{height: '100%'}} verticalAlign='middle'>
                <Grid.Column style={{maxWidth: 450}}>
                    <Header as='h2'>{title}</Header>
                    <Form size='large' loading={loading} onSubmit={onSubmit}>
                        <Segment stacked>

                            <Grid columns={2} stackable textAlign='center'>
                                <Grid.Row verticalAlign='middle'>
                                    <Grid.Column>
                                        <Form.Input
                                            fluid icon='user' iconPosition='left'
                                            label="First Name" placeholder="Name" name="firstName"
                                            type="text"
                                            onChange={onChange}
                                        />
                                    </Grid.Column>
                                    <Grid.Column>
                                        <Form.Input
                                            fluid icon='user' iconPosition='left'
                                            label="Last Name" placeholder="Name" name="lastName"
                                            type="text"
                                            onChange={onChange}
                                        />
                                    </Grid.Column>
                                </Grid.Row>
                            </Grid>

                            <br/>
                            <Form.Input
                                fluid icon='user' iconPosition='left'
                                label="Username" placeholder="Username" name="username"
                                type="text"
                                onChange={onChange}
                            />

                            <Form.Input
                                fluid icon='mail' iconPosition='left'
                                label="Email" placeholder="Email Address" name="email"
                                type="text"
                                onChange={onChange}
                            />

                            <Form.Input
                                fluid icon='lock' iconPosition='left'
                                label="Password" placeholder="Password" name="password"
                                type="password"
                                onChange={onChange}
                            />
                            <Form.Input>
                                <Checkbox label="Remember Me" type="checkbox" name="remember"/>
                            </Form.Input>
                            <Form.Button fluid color='teal' size='large' type='submit'> Log In </Form.Button>
                        </Segment>
                    </Form>
                    <Message>
                        Already registered? <Link to='/login'>Log In</Link>
                    </Message>
                </Grid.Column>
            </Grid>

        </div>

);
};

// Define properties that MUST be passed in
RegisterForm.propTypes = {
    onSubmit: PropTypes.func.isRequired,
    title: PropTypes.string.isRequired,
    message: PropTypes.string.isRequired,
    loading: PropTypes.bool.isRequired,
};

export default RegisterForm;
