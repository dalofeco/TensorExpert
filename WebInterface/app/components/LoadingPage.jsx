import React from "react";
import PropTypes from "prop-types";
import { Container, Dimmer, Header, Grid,
    Segment, Image, Loader, } from "semantic-ui-react";

/*
 * Define simple function based LoginForm component
 */
const LoadingPage = ({state}) => {

    let title = "Loading App";

    // Only change title if state given
    if (state) {
        title = "Loading Inner App Stuff";
    }

    return (
        <Grid textAlign='center' style={{height: '100%'}} verticalAlign='middle'>
            <Grid.Column style={{maxWidth: 450}}>
                <Segment>
                    <Dimmer active>
                        <Loader size='massive'>Loading</Loader>
                    </Dimmer>
                    <Header as='h2' color='teal' textAlign='center'>
                        <Image src='/img/logo.png'/> {title}
                    </Header>
                </Segment>
            </Grid.Column>
        </Grid>

    );
};

// Define properties that MUST be passed in
LoadingPage.propTypes = {
    state: PropTypes.string.optional,
};

export default LoadingPage;
