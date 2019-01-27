import React, {Component} from 'react';
import Footer from '../components/Footer';
import {connect} from 'react-redux'
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";

import PropTypes from "prop-types";

import DatasetDetails from "../components/DatasetDetails";
import DatasetCards from "../components/DatasetCards";

import LoadingPage from "../components/LoadingPage";
import {DatasetSelectAction, RefreshDatasets} from "../actions/DatasetActions";

class DatasetsContainer extends Component {


    componentDidMount = () => {

        const { dispatchRefreshDatasets } = this.props;
        dispatchRefreshDatasets();
    };

    cardClicked = (datasetID = null) => {

        const { datasets, dispatchSelectDataset } = this.props;

        if (datasets && datasets[datasetID])
            dispatchSelectDataset(datasets[datasetID]);
        else
            dispatchSelectDataset(null);

    };

    // Renders the container
    render() {

        const {dataset, datasets, loading} = this.props;

        // Loading page
        if (loading) {
            return (<LoadingPage/>);

        // Dataset mot selected
        } else if (dataset) {
            return (
                <Container style={{marginTop: '6em', paddingLeft: '6em'}}>
                    <DatasetDetails dataset={dataset} goBack={this.cardClicked}/>
                </Container>
            )
        } else if (!dataset) {
            return (
                <Container style={{marginTop: '6em', paddingLeft: '6em'}}>
                    <DatasetCards datasets={datasets} cardClicked={this.cardClicked}/>
                </Container>
            );
        }
    }
}

// Define properties that MUST be passed in
DatasetsContainer.propTypes = {
    // Is user authenticated?
    authenticated: PropTypes.bool.isRequired,
    loading: PropTypes.bool.isRequired,
    datasets: PropTypes.object.isRequired,
    dataset: PropTypes.objectOf(
        PropTypes.shape({
            name: PropTypes.string,
            author: PropTypes.string,
            description: PropTypes.string,
            date: PropTypes.string,
            vars: PropTypes.arrayOf(PropTypes.string),
            id: PropTypes.string,
            size: PropTypes.string,
        })
    ).isRequired,
};


// Maps the AuthPage's state to properties
const mapStateToProps = (state) => ({
    "authenticated": state.auth.authenticated,
    "datasets": state.datasets.datasets,
    "dataset": state.datasets.dataset,
    "loading": state.datasets.loading,
});

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {
        dispatchRefreshDatasets: () => dispatch(RefreshDatasets()),
        dispatchSelectDataset: (dataset) => dispatch(DatasetSelectAction(dataset)),
    }
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(DatasetsContainer);
