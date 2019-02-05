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
    DatasetSelectAction,
    RefreshDatasets
} from "../actions/DatasetActions";
import { DatasetsContainerModes } from "../constants/ContainerModes";

import SimpleNavbar from "../components/SimpleNavbar";
import CardsView from "../components/CardsView";
import DatasetCard from "../components/DatasetCard";
import DatasetDetails from "../components/DatasetDetails";
import Loading from "../components/Loading";



class DatasetsContainer extends Component {

    state = {
        selection: []
    };

    componentDidMount = () => {
        const {dispatchRefreshDatasets} = this.props;
        dispatchRefreshDatasets();
    };

    // Dispatches changed mode and resets selection
    changeMode = (dispatchSelectedMode, parameter=null) => {
        this.setState({selection: []});
        if (parameter)
            dispatchSelectedMode(parameter);
        else
            dispatchSelectedMode();
    };

    // A specific card (dataset) was clicked, select and inspect it
    cardClicked = (datasetID) => {

        // Get datasets prop and mode switching functions
        const {datasets, dispatchInspectMode, dispatchCardsMode} = this.props;

        if (datasetID && datasets && datasets[datasetID])
            this.changeMode(dispatchInspectMode, datasetID);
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


    deleteDatasets = () => {

        console.log("Delete Datasets!");
        console.log(this.state.selection);

    };

    // Renders the container
    render() {

        const {loading, mode} = this.props;

        // LOADING
        if (loading) {
            return (<Loading/>);

        // CARDS MODE
        } else if (mode === DatasetsContainerModes.CARDS_MODE) {

            // Get datasets to display cards
            const { datasets, dispatchCreateMode } = this.props;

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

            const { dispatchCardsMode } = this.props;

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
                    </Container>
                </div>

            )

        // INSPECT MODE
        } else if (mode === DatasetsContainerModes.INSPECT_MODE) {

            // Get dataset to display details
            const {datasets, targetID, dispatchCardsMode } = this.props;

            if (targetID) {
                return (
                    <div>
                        <SimpleNavbar inverted={false}
                                      title={datasets[targetID].name}
                                      mainAction={() => this.changeMode(dispatchCardsMode)}
                                      mainCaption="Back to Cards Mode"
                                      altCaption={"Settings"}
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
const mapDispatchToProps = dispatch => {
    return {
        dispatchRefreshDatasets: () => dispatch(RefreshDatasets()),
        dispatchSelectDataset: (dataset) => dispatch(DatasetSelectAction(dataset)),
        dispatchCreateMode: () => dispatch(DatasetCreateModeAction()),
        dispatchInspectMode: (datasetID) => dispatch(DatasetInspectModeAction(datasetID)),
        dispatchCardsMode: () => dispatch(DatasetCardsModeAction()),
    }
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(DatasetsContainer);
