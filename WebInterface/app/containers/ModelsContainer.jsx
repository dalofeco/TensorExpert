import React, {Component} from 'react';
import Footer from '../components/Footer';
import {connect} from 'react-redux'
import PropTypes from 'prop-types'
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";

import {
    ModelCardsModeAction,
    ModelCreateModeAction,
    ModelInspectModeAction,
    ModelsRefresh,
    ModelsDelete,
} from "../actions/ModelActions";

import { ModelsTypes } from "../stores/PropTypes";
import { ModelsContainerModes } from "../constants/ContainerModes";


import {DisplayErrorAction} from "../actions/UIActions";

import ModelEditor from "../containers/ModelEditor";
import SimpleNavbar from "../components/SimpleNavbar";
import CardsView from "../components/CardsView";
import ModelCard from "../components/ModelCard";
import ModelDetails from "../components/ModelDetails";
import Loading from "../components/Loading";


class ModelsContainer extends Component {

    state = {
        selection: [],
    };

    componentDidMount = () => {
        const {dispatchRefreshModels} = this.props;
        dispatchRefreshModels();
    };

    // Dispatches mode change and resets selection
    changeMode = (dispatchSelectedMode, parameter = null) => {
        this.setState({selection: []});
        if (parameter)
            dispatchSelectedMode(parameter);
        else
            dispatchSelectedMode();
    };

    // A specific card (dataset) was clicked, select and inspect it
    cardClicked = (modelID = null) => {

        // Get datasets prop and mode switching functions
        const {models, dispatchInspectMode, dispatchCardsMode} = this.props;

        console.log(models);
        console.log(modelID);

        if (models && models[modelID])
            this.changeMode(dispatchInspectMode, modelID);
        else
            this.changeMode(dispatchCardsMode);

        // Reset selection
        this.setState({selection: []})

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
    // Delete modelDetails function listener
    //
    deleteModels = () => {

        // Get dispatch delete thunk action
        const {dispatchDeleteModels, dispatchRefreshModels, dispatchError} = this.props;
        dispatchDeleteModels(this.state.selection)
        // Dispatch refresh datasets action
            .then(() => dispatchRefreshModels())
            .catch((msg) => dispatchError(msg))
    };

    // Renders the container
    render() {

        const {loading, mode} = this.props;

        // LOADING
        if (loading) {
            return (<Loading loading={loading}/>)

            // CARDS MODE
        } else if (mode === ModelsContainerModes.CARDS_MODE) {

            const {models, dispatchCreateMode} = this.props;

            return (
                <div>
                    <SimpleNavbar inverted={false}
                                  title="Models"
                                  mainAction={() => this.changeMode(dispatchCreateMode)}
                                  mainIcon="plus icon"
                                  mainCaption="Add"
                                  altAction={this.deleteModels}
                                  altCaption="Delete"
                                  altIcon="minus icon"
                    />
                    <Container id="MainAppContainer">
                        <CardsView data={models}
                                   cardClicked={this.cardClicked}
                                   cardSelected={this.cardSelected}
                                   CardType={ModelCard}
                        />
                    </Container>
                </div>
            );

            // CREATE MODE
        } else if (mode === ModelsContainerModes.CREATE_MODE) {

            const {dispatchCardsMode} = this.props;

            return (
                <div>
                    <SimpleNavbar inverted={false}
                                  title="Model Creator"
                                  mainAction={() => this.changeMode(dispatchCardsMode)}
                                  mainCaption="Back to Card View"
                                  altCaption="Settings"
                                  altAction={() => {
                                      console.log("altAction: createMode")
                                  }}
                    />
                    <div style={{marginTop: '4em'}}>
                        <ModelEditor />
                    </div>
                </div>

            )

        // INSPECT MODE
        } else if (mode === ModelsContainerModes.INSPECT_MODE) {

            const {models, targetID, dispatchCardsMode} = this.props;

            if (targetID && models && models[targetID]) {
                return (
                    <div>
                        <SimpleNavbar inverted={false}
                                      title={models[targetID].name}
                                      mainAction={() => this.changeMode(dispatchCardsMode)}
                                      mainCaption="Back to Cards Mode"
                                      altCaption={"Settings"}
                                      altAction={() => {
                                          console.log("altAction: inspectMode")
                                      }}

                        />
                        <div style={{marginTop: '4em'}}>
                            <ModelEditor model={models[targetID]}/>
                        </div>
                    </div>
                )
            } else {
                throw Error("Inspect mode for invalid ID");
            }
        }
    }
}


ModelsContainer.propTypes = {
    authenticated: PropTypes.bool.isRequired,
    models: ModelsTypes.model,
    loading: PropTypes.bool.isRequired,
    mode: PropTypes.string.isRequired,
    targetID: PropTypes.string,
};


// Maps the ModelsContainer's state to properties
const mapStateToProps = state => {
    return {
        authenticated: state.auth.authenticated,
        models: state.models.models,
        loading: state.models.loading,
        mode: state.models.mode,
        targetID: state.models.targetID,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
    dispatchDeleteModels: ModelsDelete,
    dispatchRefreshModels: ModelsRefresh,
    dispatchCreateMode: ModelCreateModeAction,
    dispatchInspectMode: ModelInspectModeAction,
    dispatchCardsMode: ModelCardsModeAction,
    dispatchErrorAction: DisplayErrorAction,

};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(ModelsContainer);
