import React, {Component} from 'react';
import ReactDOM from "react-dom";
import { connect } from "react-redux"
import PropTypes from 'prop-types';
import {Button, Card, Form, Grid, Header, Segment, TextArea} from "semantic-ui-react";

import Loading from "../components/Loading";
import DatasetCard from "../components/DatasetCard";
import ModelCard from "../components/ModelCard";
import {GetDatasetData} from "../actions/DatasetActions";


class TrainerWindow extends Component {

    // Define websocket class variable
    websocket = null;

    // Initialize local state
    state = {
        active: false,
        logDump: "",
        datasetEdit: null,
        modelEdit: null,
    };


    //
    // Subscribe websocket
    //
    subscribe = () => {

        const {trainer} = this.props;
        const {active} = this.state;

        if (!active) {

            let first = true;

            // Create new websocket connection
            this.websocket = new WebSocket("wss://localhost/trainers/startTrainer/status");

            // Define on open listener
            this.websocket.onopen = (event) => {

                // Send trainer id to subscribe
                this.websocket.send(trainer.trainer_id);

                // Reset log dump state
                this.setState({
                    logDump: "",
                });
            };

            // Define on message listener
            this.websocket.onmessage = (event) => {

                // Make sure event data is accessible as string
                if (event && event.data) {

                    let newLogMessages = "";

                    // If first message
                    if (first) {
                        first = false;
                        // Extract message and add to state logDump
                        const logs = JSON.parse(event.data)['logs'];

                        // Create string from array of lines
                        logs.forEach((line) => newLogMessages += (line.toString() + '\n'));


                        // Not first message
                    } else {
                        newLogMessages = event.data.toString();
                    }

                    // Update state
                    this.setState((prevState) => {
                        const prevDump = prevState.logDump;
                        const newLogDump = prevDump + "\n" + newLogMessages;
                        return {
                            logDump: newLogDump,
                            active: true,
                        }
                    });

                } else console.log("Ignoring non string message");
            };

            // Define on close listener
            this.websocket.onclose = (event) => {
                this.setState({
                    active: false,
                });
            };


        } else {
            // If websocket specified and active
            if (this.websocket) {

                // Close websocket connection and set class var to null
                this.websocket.close();
                this.websocket = null;
            }

            // Set active to false
            this.setState({
                active: false,
            });
        }
    };

    componentDidUpdate = () => {
        const {trainerTextArea} = this.refs;
        if (trainerTextArea) {
            const trainerTextAreaRef = trainerTextArea.ref;
            const scrollHeight = trainerTextAreaRef.scrollHeight;
            // const clientHeight = trainerTextAreaRef.clientHeight;
            ReactDOM.findDOMNode(trainerTextAreaRef).scrollTop = scrollHeight;
        }
    };

    // On click dataset card
    datasetClicked = () => {
        const { dataset } = this.props;
        // Update state
        this.setState({ datasetEdit: dataset.dataset_id })
    };

    // On click model card
    modelClicked = () => {
        const { model } = this.props;
        // Update state
        this.setState({ modelEdit: model.model_id })
    };


    //
    // Render component
    //
    render = () => {

        const {title, loading, trainer, dataset, model, startTrainer, onError} = this.props;

        // Get log dump from state
        const { active, logDump, modelEdit, datasetEdit } = this.state;

        if (loading) return (<Loading loading={loading}/>);

        // TRAINING MODE
        else {
            return (
                <div>
                    <Segment>
                        <Header>{title}</Header>

                        <Grid>
                            <Grid.Row style={{height: '100%'}}>
                                <Grid.Column width={10}>
                                    <Form>
                                        <TextArea ref='trainerTextArea' rows={30} style={{scrollBehavior: 'auto'}}
                                                  value={logDump}/>
                                    </Form>
                                </Grid.Column>
                                <Grid.Column width={6}>
                                    <Card.Group itemsPerRow={2}>
                                        <DatasetCard compact data={dataset} cardClicked={this.datasetClicked}/>
                                        <ModelCard compact data={model} cardClicked={this.modelClicked}/>
                                    </Card.Group>
                                    <Segment style={{float: 'bottom'}}>
                                        <Button style={{width: '100%'}} onClick={this.subscribe}
                                                color={active ? 'red' : 'green'}>
                                            {active ? "Disconnect from Trainer" : "Connect to Trainer"}
                                        </Button>
                                        <div style={{margin: '1em'}}/>
                                        <Button style={{width: '100%'}}
                                                onClick={() => startTrainer(trainer.trainer_id)}
                                                color={trainer.training ? 'red' : 'green'}>
                                            {trainer.training ? "Stop Trainer" : "Start Trainer"}
                                        </Button>
                                    </Segment>
                                </Grid.Column>
                            </Grid.Row>
                        </Grid>
                    </Segment>
                </div>
            )
        }
    }
}

TrainerWindow.propTypes = {
    title: PropTypes.string.isRequired,
    loading: PropTypes.bool.isRequired,
    trainer: PropTypes.object.isRequired,
    dataset: PropTypes.object.isRequired,
    model: PropTypes.object.isRequired,
    startTrainer: PropTypes.func.isRequired,
    onError: PropTypes.func.isRequired,
};

const mapStateToProps = state => ({

    loading: state.trainers.loading,
    datasets: state.datasets.datasets,
    trainers: state.trainers.trainers,


});

const mapDispatchToProps = {
    dispatchGetDatasetData: GetDatasetData,
};

export default connect(
    mapStateToProps,
    mapDispatchToProps)
(TrainerWindow);
