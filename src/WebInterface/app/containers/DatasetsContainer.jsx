import React, {Component} from 'react';
import Footer from '../components/Footer';
import {connect} from 'react-redux'
import {
    Button,
    Container, Divider, Grid,
    Header, Icon, Image, List, Menu, Segment
} from "semantic-ui-react";

import PropTypes from "prop-types";

import {
    DatasetCardsModeAction,
    DatasetCreateModeAction,
    DatasetInspectModeAction,
    RefreshDatasets,
    CreateDataset,
    DeleteDatasets, GetDatasetData,
} from "../actions/DatasetActions";
import {DatasetsContainerModes} from "../constants/ContainerModes";

import SimpleNavbar from "../components/SimpleNavbar";
import CardsView from "../components/CardsView";
import DatasetForm from "../components/DatasetForm";
import DatasetCard from "../components/DatasetCard";
import DatasetDetails from "../components/DatasetDetails";
import Loading from "../components/Loading";
import { DisplayErrorAction } from "../actions/UIActions";

// Strict directive
"use strict";

class DatasetsContainer extends Component {

    // Define initial state containing selection array
    state = {
        selection: []
    };

    componentDidMount = () => {
        const { dispatchRefreshDatasets, dispatchError } = this.props;
        dispatchRefreshDatasets().catch((msg) => dispatchError(msg));
    };

    // Dispatches changed mode and resets selection
    changeMode = (dispatchSelectedMode, parameter = null) => {
        this.setState({selection: []});
        if (parameter)
            dispatchSelectedMode(parameter);
        else
            dispatchSelectedMode();
    };

    // A specific card (dataset) was clicked, select and inspect it
    cardClicked = (datasetID) => {

        // Get datasets prop and mode switching functions
        const {datasets, dispatchInspectMode, dispatchCardsMode, dispatchGetDatasetData, dispatchError} = this.props;

        if (datasetID && datasets && datasets[datasetID])
            if (datasets[datasetID].data) {
                this.changeMode(dispatchInspectMode, datasetID)
            } else {
                dispatchGetDatasetData(datasetID)
                    .then(() => this.changeMode(dispatchInspectMode, datasetID))
                    .catch((msg) => dispatchError(msg));
            }
        else
            this.changeMode(dispatchCardsMode);

    };

    // A specific card (dataset) was selected
    cardSelected = (id) => {

        // Make sure selected is in selection
        if (this.state.selection.includes(id)) {

            // Update the state
            this.setState((state, props) => {
                return {
                    // Remove id from selection via filter for new array
                    selection: state.selection.filter((selection_id) => {
                        return selection_id !== id
                    })
                }
            });

            // Dataset id deselection
        } else {
            // Update the state
            this.setState((state, props) => {
                return {
                    selection: [...state.selection, id]
                }
            });
        }
    };

    //
    // Method for creating dataset (form listener)
    //
    createDataset = (details) => {

        // Create list for missing keys
        let missing = [];

        // Iterate through all key properties
        for (let key in details) {
            if (details.hasOwnProperty(key)) {

                // If not specified, add to missing list
                if (key !== "sets" && !details[key]) {
                    missing.push(key);
                }
            }
        }

        // If none are missing
        if (missing.length === 0) {

            // Get the dispatch thunk action
            const {dispatchCreateDataset, dispatchRefreshDatasets, dispatchError } = this.props;

            // Create a dataset and refresh on success
            dispatchCreateDataset(details)
                .then(() => dispatchRefreshDatasets())
                .catch((msg) => dispatchError(msg));
        } else {
            console.log("Rejected by container: missing variables");
            console.log(missing);
        }
    };

    //
    // Delete dataset function listener
    //
    deleteDatasets = () => {

        // Get dispatch delete thunk action
        const { dispatchDeleteDatasets, dispatchRefreshDatasets, dispatchError } = this.props;
        dispatchDeleteDatasets(this.state.selection)
            // Dispatch refresh datasets action
            .then(() => dispatchRefreshDatasets())
            .catch((msg)=> dispatchError(msg))
    };

    // Renders the container
    render() {

        const {loading, mode} = this.props;

        // LOADING
        if (loading) {
            return (<Loading loading={loading}/>);

        // CARDS MODE
        } else if (mode === DatasetsContainerModes.CARDS_MODE) {

            // Get datasets to display cards
            const {datasets, dispatchCreateMode} = this.props;

            return (
                <div>
                    <SimpleNavbar inverted={false}
                                  title="Datasets"
                                  mainAction={() => this.changeMode(dispatchCreateMode)}
                                  mainIcon="plus icon"
                                  mainCaption="Add"
                                  altAction={this.deleteDatasets}
                                  altCaption="Delete"
                                  altIcon="minus icon"
                    />
                    <Container id="MainAppContainer">
                        <CardsView data={datasets}
                                   cardClicked={this.cardClicked}
                                   cardSelected={this.cardSelected}
                                   CardType={DatasetCard}
                        />
                    </Container>
                </div>
            );

        // CREATE MODE
        } else if (mode === DatasetsContainerModes.CREATE_MODE) {

            const {dispatchCardsMode} = this.props;

            return (
                <div>
                    <SimpleNavbar inverted={false}
                                  title="Datasets"
                                  mainAction={() => this.changeMode(dispatchCardsMode)}
                                  mainCaption="Back to Card View"
                                  altCaption="Settings"
                                  altAction={() => {
                                      console.log("altAction: createMode")
                                  }}
                    />
                    <Container id="MainAppContainer">
                        <DatasetForm
                            title="Create Dataset"
                            loading={loading}
                            createDataset={this.createDataset}
                            onError={this.props.dispatchError}
                        />
                    </Container>
                </div>

            )

            // INSPECT MODE
        } else if (mode === DatasetsContainerModes.INSPECT_MODE) {

            // Get dataset to display details
            const {datasets, targetID, dispatchCardsMode} = this.props;

            if (targetID) {
                return (
                    <div>
                        <SimpleNavbar inverted={false}
                                      title={datasets[targetID].name}
                                      mainAction={() => this.changeMode(dispatchCardsMode)}
                                      mainCaption="Back to Cards Mode"
                                      altCaption="Settings"
                                      altAction={() => {
                                          console.log("altAction: inspectMode")
                                      }}

                        />
                        <Container id="MainAppContainer">
                            <DatasetDetails dataset={datasets[targetID]}/>
                        </Container>
                    </div>
                )
            } else throw Error("Whoops! Inspect mode for no selected dataset!");
        }
    }
}

// Define properties that MUST be passed in
DatasetsContainer.propTypes = {
    // Is user authenticated?
    authenticated: PropTypes.bool.isRequired,
    datasets: PropTypes.object.isRequired,
    loading: PropTypes.bool.isRequired,
    mode: PropTypes.string.isRequired,
    targetID: PropTypes.string.isRequired,
};


// Maps the AuthPage's state to properties
const mapStateToProps = (state) => ({
    authenticated: state.auth.authenticated,
    datasets: state.datasets.datasets,
    loading: state.datasets.loading,
    mode: state.datasets.mode,
    targetID: state.datasets.targetID,
});

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
    dispatchRefreshDatasets: RefreshDatasets,
    dispatchCreateMode: DatasetCreateModeAction,
    dispatchInspectMode: DatasetInspectModeAction,
    dispatchCardsMode: DatasetCardsModeAction,
    dispatchCreateDataset: CreateDataset,
    dispatchDeleteDatasets: DeleteDatasets,
    dispatchGetDatasetData: GetDatasetData,
    dispatchError: DisplayErrorAction,
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(DatasetsContainer);
