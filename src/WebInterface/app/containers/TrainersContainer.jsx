import React, {Component} from 'react';
import {connect} from 'react-redux'
import PropTypes from 'prop-types'
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";

import SimpleNavbar from "../components/SimpleNavbar";
import Loading from "../components/Loading";

import CardsView from "../components/CardsView";
import TrainerCard from "../components/TrainerCard";
import TrainerDetails from "../components/TrainerDetails";
import TrainerForm from "../components/TrainerForm";

import { TrainersContainerModes }  from "../constants/ContainerModes";

import { RefreshModels } from "../actions/ModelActions";
import { RefreshDatasets } from "../actions/DatasetActions";
import { DisplayErrorAction } from "../actions/UIActions";
import {
    CreateTrainer,
    DeleteTrainers,
    TrainerCardsModeAction,
    TrainerCreateModeAction,
    TrainerInspectModeAction,
    RefreshTrainers, StartTrainer, TrainerTrainModeAction
} from "../actions/TrainerActions";
import TrainerWindow from "../components/TrainerWindow";



class TrainersContainer extends Component {

    // Define initial state containing selection array
    state = {
        selection: [],
    };

    // Run on component mounting
    componentDidMount = () => {
        const { dispatchRefreshDatasets, dispatchRefreshModels, dispatchRefreshTrainers, dispatchError } = this.props;
        dispatchRefreshDatasets()
            .then(() => dispatchRefreshModels())
            .then(() => dispatchRefreshTrainers())
            .catch((msg) => dispatchError(msg));
    };

    // Dispatches changed mode and resets selection
    changeMode = (dispatchSelectedMode, parameter = null) => {
        this.setState({selection: []});
        if (parameter)
            dispatchSelectedMode(parameter);
        else
            dispatchSelectedMode();
    };

    // Card has been clicked for trainer_id
    onCardClicked = (trainer_id) => {

        const {trainers, dispatchTrainMode, dispatchError} = this.props;

        // If trainer for id is specified, enter to inspect mode for specified id
        if (trainer_id && trainers && trainers[trainer_id]) {
            this.changeMode(dispatchTrainMode, trainer_id)
        } else {
            dispatchError("Could not find specified id in local store.")
        }
    };

    // A specific card (dataset) was selected
    onCardSelected = (id) => {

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
    // Create trainer function listener
    //
    createTrainer = (details) => {

        // Create list for missing keys
        let missing = [];

        // Iterate through all key properties
        for (let key in details) {
            if (details.hasOwnProperty(key)) {

                // If not specified, add to missing list
                if (!details[key]) {
                    missing.push(key);
                }
            }
        }

        // If none are missing
        if (missing.length === 0) {

            // Get dispatch create thunk action
            const { dispatchCreateTrainer, dispatchRefreshTrainers, dispatchError } = this.props;
            dispatchCreateTrainer(details)
            // Dispatch refresh trainers action and catch errs
                .then(() => dispatchRefreshTrainers())
                .catch((msg) => dispatchError(msg));

        } else {
            console.log("Rejected by container: missing variables");
            console.log(missing);
        }
    };

    //
    // Delete trainers function listener
    //
    deleteTrainers = () => {

        // Get dispatch delete thunk action
        const { dispatchDeleteTrainers, dispatchRefreshTrainers, dispatchError } = this.props;
        dispatchDeleteTrainers(this.state.selection)
            // Dispatch refresh trainers action and catch errs
            .then(() => dispatchRefreshTrainers())
            .catch((msg) => dispatchError(msg));
    };

    //
    // Start trainer function listener
    //
    startTrainer = (trainer_id) => {

        // Get dispatch startTrainer thunk action
        const { dispatchStartTrainer, dispatchError } = this.props;
        dispatchStartTrainer(trainer_id)
            // Catch errors and dispatch handler
            .catch((msg) => dispatchError(msg));
    };

    //
    // Render trainer content
    //
    render = () => {

        // Get loading state and mode
        const { loading, mode } = this.props;

        // Loading
        // if (loading) {
        //     return (<Loading loading={loading}/>);

        // CARDS MODE
        if (mode === TrainersContainerModes.CARDS_MODE) {

            // Get trainers
            const { trainers, dispatchCreateMode } = this.props;

            return (
                <div>
                    <SimpleNavbar inverted={false}
                                  title="Trainer"
                                  mainCaption="Add"
                                  mainIcon="plus icon"
                                  mainAction={() => this.changeMode(dispatchCreateMode)}
                                  altAction={this.deleteTrainers}
                                  altCaption="Delete"
                                  altIcon="minus icon"
                    />
                    <Container id="MainAppContainer">
                        <CardsView data={trainers}
                                   CardType={TrainerCard}
                                   cardClicked={this.onCardClicked}
                                   cardSelected={this.onCardSelected}/>
                    </Container>

                </div>
            )

        // INSPECT MODE
        } else if (mode === TrainersContainerModes.INSPECT_MODE) {

            // Get trainers
            const {trainers, targetID, dispatchCardsMode} = this.props;

            if (targetID) {
                return (
                    <div>
                        <SimpleNavbar inverted={false}
                                      title={trainers[targetID].name}
                                      mainAction={() => this.changeMode(dispatchCardsMode)}
                                      mainCaption="Back to Cards Mode"
                                      altCaption="Settings"
                                      altAction={() => {
                                          console.log("altAction: inspectMode")
                                      }}
                        />
                        <Container id="MainAppContainer">
                            <TrainerDetails trainer={trainers[targetID]}/>
                        </Container>
                    </div>
                );
            } else throw Error("Whoops! Inspect mode for no selected dataset!");

        // CREATE MODE
        } else if (mode === TrainersContainerModes.CREATE_MODE) {

            const {datasets, models, dispatchCardsMode, dispatchError} = this.props;

            return (
                <div>
                    <SimpleNavbar inverted={false}
                                  title="Trainers"
                                  mainAction={() => this.changeMode(dispatchCardsMode)}
                                  mainCaption="Back to Card View"
                                  altCaption="Settings"
                                  altAction={() => {
                                      console.log("altAction: createMode")
                                  }}
                    />
                    <Container id="MainAppContainer">
                        <TrainerForm
                            title="Create Trainer"
                            loading={loading}
                            onError={dispatchError}
                            dataset_ids={Object.keys(datasets)}
                            model_ids={Object.keys(models)}
                            createTrainer={this.createTrainer}
                        />
                    </Container>
                </div>
            )

            // TRAIN MODE
        } else if (mode === TrainersContainerModes.TRAIN_MODE) {

            // Get target id and make sure it's provided
            const { trainers, targetID } = this.props;
            if (targetID && trainers[targetID]) {

                const { models, datasets, dispatchError, dispatchCardsMode } = this.props;
                const trainer = trainers[targetID];

                return (
                    <div>
                        <SimpleNavbar inverted={false}
                                      title={trainers[targetID].name}
                                      mainAction={() => this.changeMode(dispatchCardsMode)}
                                      mainCaption="Back to Cards Mode"
                                      altCaption="Settings"
                                      altAction={() => {
                                          console.log("altAction: trainMode")
                                      }}
                        />
                        <div style={{margin: '6em', marginRight: '4em', marginLeft: '4em'}}>
                            <TrainerWindow
                                title="Training"
                                loading={loading}
                                trainer={trainer}
                                dataset={datasets[trainer.dataset_id]}
                                model={models[trainer.model_id]}
                                startTrainer={this.startTrainer}
                                onError={dispatchError}
                            />
                        </div>
                    </div>
                );

            } else throw Error("Whoops! Train mode for no selected dataset!")
        } else throw Error("Unrecognized mode for TrainersContainer")
    }
}


// Define property types
TrainersContainer.propTypes = {
    authenticated: PropTypes.bool.isRequired,
    trainers: PropTypes.object.isRequired,
    datasets: PropTypes.object.isRequired,
    models: PropTypes.object.isRequired,
    loading: PropTypes.bool.isRequired,
    mode: PropTypes.string.isRequired,
    targetID: PropTypes.string,
};

// Maps the ModelsContainer's state to properties
const mapStateToProps = state => {
    return {
        authenticated: state.auth.authenticated,
        trainers: state.trainers.trainers,
        models: state.models.models,
        datasets: state.datasets.datasets,
        loading: state.trainers.loading,
        mode: state.trainers.mode,
        targetID: state.trainers.targetID,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
    dispatchStartTrainer: StartTrainer,
    dispatchCreateTrainer: CreateTrainer,
    dispatchDeleteTrainers: DeleteTrainers,
    dispatchRefreshTrainers: RefreshTrainers,
    dispatchRefreshModels: RefreshModels,
    dispatchRefreshDatasets: RefreshDatasets,
    dispatchCreateMode: TrainerCreateModeAction,
    dispatchInspectMode: TrainerInspectModeAction,
    dispatchTrainMode: TrainerTrainModeAction,
    dispatchCardsMode: TrainerCardsModeAction,
    dispatchError: DisplayErrorAction,
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(TrainersContainer);
