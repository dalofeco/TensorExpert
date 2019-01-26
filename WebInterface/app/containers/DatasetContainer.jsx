import React, {Component} from 'react';
import Footer from '../components/Footer';
import {connect} from 'react-redux'
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";
import DatasetDetails from "../components/DatasetDetails";
import LoadingPage from "../components/LoadingPage";
import { RefreshDatasets } from "../actions/DatasetActions";

class DatasetContainer extends Component {

    componentDidMount = () => {
        this.props.refeshDatasets();
    };

    // Renders the container
    render() {

        const { datasets } = this.state;

        if (datasets.loading)
            return (
                <Container style={{marginTop: '6em', paddingLeft: '6em'}}>
                    <DatasetDetails datasets={datasets.details}/>
                </Container>
            );
        else return (<LoadingPage/>)
    }
}


// Maps the AuthPage's state to properties
const mapStateToProps = (state) => ({
    "authenticated": state.auth.authenticated,
});

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
        refreshDatasets: RefreshDatasets,
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(DatasetContainer);
