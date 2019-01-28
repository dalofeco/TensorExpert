import React, {Component} from 'react';
import {connect} from 'react-redux';
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";

import AgentStatus from "../components/AgentStatus";
import {FetchStatusAction} from "../actions/AgentActions";

class Dashboard extends Component {

    componentDidMount() {

        const {dispatchFetchStatus} = this.props;
        dispatchFetchStatus();

    }

    // Renders the container
    render() {

        const {agentStatus} = this.props;

        return (
            <div>
                <Container center algined grid style={{marginTop: '6em'}}>

                    <Container text style={{marginTop: '1em'}}>
                        <Header as='h1'>Dashboard</Header>
                        <p>This is a basic fixed menu template using fixed size containers.</p>
                        <p>
                            A text container is used for the main container, which is useful for single column layouts.
                        </p>
                    </Container>
                    <div style={{marginTop: '2em'}}>
                        <Header as='h2'>Agent Status</Header>
                        <AgentStatus status={agentStatus}/>
                    </div>
                </Container>
                <Segment inverted vertical style={{margin: '5em 0em 0em', padding: '5em 0em'}}>
                    <Container textAlign='center'>
                        <Grid divided inverted stackable>
                            <Grid.Row>
                                <Grid.Column width={3}>
                                    <Header inverted as='h4' content='Group 1'/>
                                    <List link inverted>
                                        <List.Item as='a'>Link One</List.Item>
                                        <List.Item as='a'>Link Two</List.Item>
                                        <List.Item as='a'>Link Three</List.Item>
                                        <List.Item as='a'>Link Four</List.Item>
                                    </List>
                                </Grid.Column>
                                <Grid.Column width={3}>
                                    <Header inverted as='h4' content='Group 2'/>
                                    <List link inverted>
                                        <List.Item as='a'>Link One</List.Item>
                                        <List.Item as='a'>Link Two</List.Item>
                                        <List.Item as='a'>Link Three</List.Item>
                                        <List.Item as='a'>Link Four</List.Item>
                                    </List>
                                </Grid.Column>
                                <Grid.Column width={3}>
                                    <Header inverted as='h4' content='Group 3'/>
                                    <List link inverted>
                                        <List.Item as='a'>Link One</List.Item>
                                        <List.Item as='a'>Link Two</List.Item>
                                        <List.Item as='a'>Link Three</List.Item>
                                        <List.Item as='a'>Link Four</List.Item>
                                    </List>
                                </Grid.Column>
                                <Grid.Column width={7}>
                                    <Header inverted as='h4' content='Footer Header'/>
                                    <p>
                                        Extra space for a call to action inside the footer that could help re-engage
                                        users.
                                    </p>
                                </Grid.Column>
                            </Grid.Row>
                        </Grid>

                        <Divider inverted section/>
                        <Image centered size='mini' src='/img/logo.png'/>
                        <List horizontal inverted divided link>
                            <List.Item as='a' href='#'>
                                Site Map
                            </List.Item>
                            <List.Item as='a' href='#'>
                                Contact Us
                            </List.Item>
                            <List.Item as='a' href='#'>
                                Terms and Conditions
                            </List.Item>
                            <List.Item as='a' href='#'>
                                Privacy Policy
                            </List.Item>
                        </List>
                    </Container>
                </Segment>
            </div>
        );
    }
}


// Maps the AuthPage's state to properties
const mapStateToProps = state => {
    return {
        "authenticated": state.auth.authenticated,
        "sidebar": state.ui.sidebar,
        "agentStatus": state.agents.status,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {
        dispatchFetchStatus: () => dispatch(FetchStatusAction())
    }
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(Dashboard);
