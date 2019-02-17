import React, {Component} from 'react';
import PropTypes from 'prop-types';
import {Button, Form, Grid, Header, Segment, TextArea} from "semantic-ui-react";
import Loading from "./Loading";


class TrainerWindow extends Component {

    // Define websocket class variable
    websocket = null;

    // Initialize local state
    state = {
        active: false,
        logDump: "",
    };


    //
    // Subscribe websocket
    //
    subscribe = () => {

        const { trainer, startTrainer } = this.props;
        const { active, logDump } = this.state;

        if (!active) {

            // Create new websocket connection
            this.websocket = new WebSocket("wss://localhost/trainers/train/status");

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

                    console.log(event.data);

                    // Extract message and add to state logDump
                    const message = JSON.parse(event.data)['message'];
                    this.setState({
                        logDump: logDump.concat("\n", message),
                        active: true,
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


    //
    // Render component
    //
    render = () => {

        const {title, loading, trainer, dataset, model, startTrainer, onError} = this.props;

        // Get log dump from state
        const { active, logDump } = this.state;

        // LOADING MODE
        if (loading) return (<Loading loading={loading}/>);

        // TRAINING MODE
        else {
            return (
                <div>
                    <Segment>
                        <Header>{title}</Header>

                        <Grid>
                            <Grid.Row style={{height: '70%'}}>
                                <Grid.Column width={10}>
                                    <Form>
                                        <TextArea value={logDump}/>
                                    </Form>
                                </Grid.Column>
                                <Grid.Column>
                                    <Segment>
                                        <Button onClick={this.subscribe} color={active ? 'red' : 'green'}>
                                            {active ? "Disconnect from Trainer" : "Connect to Trainer"}
                                        </Button>
                                    </Segment>
                                    <Segment>
                                        <Button onClick={() => startTrainer(trainer.trainer_id)} color={trainer.training ? 'red' : 'green'}>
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

export default TrainerWindow;
