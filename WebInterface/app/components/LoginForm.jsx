import React  from "react";
import PropTypes from "prop-types";
import { Segment, Form, Message, Button, Checkbox, Container, Header } from "semantic-ui-react";

/*
 * Define simple function based LoginForm component
 */
const LoginForm = ({username, password, title, message, onChange, onSubmit, loading}) => {
    return (
        <Container>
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
                New to us? <a href='#'>Sign Up</a>
            </Message>

        </Container>

    );
}

// Define properties that MUST be passed in
LoginForm.propTypes = {
    onSubmit: PropTypes.func.isRequired,
    title: PropTypes.string.isRequired,
    message: PropTypes.string.isRequired,
    loading: PropTypes.bool.isRequired,
};

export default LoginForm;
