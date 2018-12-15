import React, {Component} from 'react';
import Footer from '../components/Footer';
import {connect} from 'react-redux'
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";
import ModelSummary from "../components/ModelSummary";

class ModelsContainer extends Component {

    // Renders the container
    render() {
        return (

            <Container style={{marginTop: '6em', paddingLeft: '6em'}}>
                <Grid>
                    <Grid.Row>
                        <Grid.Column width='8'>
                            <ModelSummary num='1'/>
                        </Grid.Column>
                        <Grid.Column width='8'>
                            <ModelSummary num='2'/>
                        </Grid.Column>
                    </Grid.Row>
                    <Grid.Row>
                        <Grid.Column width='8'>
                            <ModelSummary num='3'/>
                        </Grid.Column>
                        <Grid.Column width='8'>
                            <ModelSummary num='4'/>
                        </Grid.Column>
                    </Grid.Row>
                </Grid>
            </Container>
        );
    }
}


// Maps the AuthPage's state to properties
const mapStateToProps = state => {
    return {
        "authenticated": state.auth.authenticated,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {}
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(ModelsContainer);
