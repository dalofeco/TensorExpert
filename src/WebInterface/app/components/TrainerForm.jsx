import React, {Component} from "react";
import {Form, Grid, Header, Icon, Segment} from "semantic-ui-react";
import PropTypes from "prop-types";
import {TrainerTypes} from "../constants/TrainerTypes";

class TrainerForm extends Component {

    // Predefine state outline
    state = {
        trainer_id: null,
        author: null,
        name: null,
        dataset_id: null,
        model_id: null,
        type: TrainerTypes.SEQUENTIAL_MODEL_TRAINER.value,
    };

    // Update inner state on form value change
    onChange = (e, data=null) => {
        if (data && data.name)
            this.setState({[data.name]: data.value});
        else if (e && e.target && e.target.name)
            this.setState({[e.target.name]: e.target.value});
    };

    // Submit trainer create function
    onSubmit = () => {

        // Extract values from state
        const {
            trainer_id, name, author, dataset_id, model_id, type
        } = this.state;

        // Define details in single object
        let details = {
            trainer_id, name, author, dataset_id, model_id, type
        };

        // Get missing key values
        let missing = [];

        // Iterate through all key properties
        for (const key in details) {
            if (details.hasOwnProperty(key)) {

                // If not specified, add to missing list
                if (!details[key]) {
                    missing.push(key);
                }
            }
        }

        // If none are missing
        if (missing.length === 0) {

            // Create the new trainer
            const {createTrainer} = this.props;
            createTrainer(details)

        } else {

            // Define an error msg
            let message = "Missing required values in form: (";

            // Add an entry in msg for each key missing
            for (let i in missing) {
                message = message + missing[i] + ", ";
            }

            // Remove trailing comma and space
            message = message.substring(0, message.length-2);

            // Add to message
            message = message + ")";

            // Call error func for missing fields
            const { onError } = this.props;
            onError(message, "Try again");
        }
    };

    // Generates options dicts for dropdown options
    generateOptions = (optionsList) => {

        // Define options
        let options = [];

        // Iterate through list
        for (let i = 0; i < optionsList.length; i++) {
            options.push({text: optionsList[i], value: optionsList[i]})
        }

        return options;
    };


    // Render function
    render = () => {

        // Get required props
        const { title, loading, model_ids, dataset_ids } = this.props;

        // Get state bindings
        const {
            trainer_id, name, author, dataset_id, model_id, type
        } = this.state;

        return (
            <div className='login-form' style={{marginTop: '3em'}}>
                <Grid textAlign='center' style={{height: '100%'}} verticalAlign='middle'>
                    <Grid.Column style={{maxWidth: '80%'}}>
                        <Segment stacked>

                            <Header as='h2'>{title}</Header>
                            <Form size='large' loading={loading} onSubmit={this.onSubmit}>
                                <Grid textAlign='left' style={{width: '100%'}}>
                                    <Grid.Row>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='user' iconPosition='left'
                                                label="Trainer ID" placeholder="Trainer ID" name="trainer_id"
                                                type="text"
                                                onChange={this.onChange}
                                                value={trainer_id}
                                                required
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Trainer Name" placeholder="Name" name="name"
                                                type="text"
                                                onChange={this.onChange}
                                                value={name}
                                                required
                                            />
                                        </Grid.Column>
                                    </Grid.Row>
                                    <Grid.Row>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Author" placeholder="Author" name="author"
                                                type="text"
                                                onChange={this.onChange}
                                                value={author}
                                                required
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Dropdown label="Trainer Type"
                                                           fluid selection
                                                           options={Object.values(TrainerTypes)}
                                                           name="type"
                                                           onChange={this.onChange}
                                                           value={type}
                                                           required
                                            />
                                        </Grid.Column>
                                    </Grid.Row>
                                    <Grid.Row>
                                        <Grid.Column width={8}>
                                            <Form.Dropdown label="Dataset ID"
                                                           fluid selection
                                                           options={this.generateOptions(dataset_ids)}
                                                           name="dataset_id"
                                                           onChange={this.onChange}
                                                           value={dataset_id}
                                                           required
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Dropdown label="Model ID"
                                                           fluid selection
                                                           options={this.generateOptions(model_ids)}
                                                           name="model_id"
                                                           onChange={this.onChange}
                                                           value={model_id}
                                                           required
                                            />
                                        </Grid.Column>
                                    </Grid.Row>
                                    <Grid.Row>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Something Else" placeholder="20" name="something"
                                                type="number"
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Button fluid color='teal' size='large' type='submit'> Create
                                                Trainer </Form.Button>
                                        </Grid.Column>
                                    </Grid.Row>
                                </Grid>
                            </Form>
                        </Segment>
                    </Grid.Column>
                </Grid>

            </div>
        );
    }
};

TrainerForm.propTypes = {
    title: PropTypes.string.isRequired,
    loading: PropTypes.bool.isRequired,
    createTrainer: PropTypes.func.isRequired,
    onError: PropTypes.func.isRequired,
    model_ids: PropTypes.arrayOf(PropTypes.string),
    dataset_ids: PropTypes.arrayOf(PropTypes.string),
};

export default TrainerForm;
