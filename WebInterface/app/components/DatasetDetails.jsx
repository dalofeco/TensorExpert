import React, {Component} from 'react';
import Footer from '../components/Footer';
import {connect} from 'react-redux'
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";
import DatasetCard from "../components/DatasetCard";

class DatasetContainer extends Component {

    // Renders the container
    render = () => {

        const { Layout } = this.props;

        return (

            <Container style={{marginTop: '6em', paddingLeft: '6em'}}>

                <Layout>

                </Layout>

            </Container>
        );
    }
}


// Maps the AuthPage's state to properties
const mapStateToProps = state => {
    return {
        "authenticated": state.auth.authenticated,
        "datasets": state.datasets.datasets,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {}
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(DatasetContainer);
