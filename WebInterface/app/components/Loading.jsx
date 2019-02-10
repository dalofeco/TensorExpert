import React from "react";
import PropTypes from "prop-types";
import {
    Container, Dimmer, Header, Grid,
    Segment, Image, Loader,
} from "semantic-ui-react";
import VictoryLoading from "./VictoryLoading";

/*
 * Define simple function based LoginForm component
 */
const Loading = (duration=1000) => {

    return (
        <Container id="MainAppContainer" style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            paddingRight: '16em',
            paddingTop: '8em'}}
        >

            <VictoryLoading style={{maxWidth: '50%'}} duration={duration}/>

        </Container>

    );
};

// Define properties that MUST be passed in
Loading.propTypes = {};

export default Loading;
