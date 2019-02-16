import React, {Component} from "react";
import {Form, Grid, Header, Icon, Segment} from "semantic-ui-react";
import PropTypes from "prop-types";

class DatasetForm extends Component {

    // Predefine state outline
    state = {
        dataset_id: null,
        name: null,
        author: null,
        description: null,
        variables: null,
        interval_start: 1549400397,
        interval_end: 1549525397,
        time_range: 120,
        lookahead: 20,
        step_size: 20,
        exchange: "GDAX",
        currency_pair: "BTC-USD",
        sets: null,
    };

    // Update inner state on form value change
    onChange = (e) => {
        this.setState({[e.target.name]: e.target.value});
    };

    // Submit dataset create function
    onSubmit = () => {

        // Extract values from state
        const {
            dataset_id, name, author, description, variables,
            interval_start, interval_end, time_range, lookahead, step_size,
            exchange, currency_pair, sets
        } = this.state;

        let details = {
            dataset_id, name, author, description, variables,
            time_interval: [interval_start, interval_end],
            time_range, lookahead, step_size,
            exchange, currency_pair, sets
        };

        // Get missing key values
        let missing = [];

        // Iterate through all key properties
        for (const key in details) {
            if (details.hasOwnProperty(key)) {

                // If not specified, add to missing list
                if (key !== "sets" && !details[key]) {
                    missing.push(key);
                }
            }
        }

        // If none are missing
        if (missing.length === 0) {

            // Split variables string into array
            details['variables'] = variables.replace(/ /g, "").split(',');

            // Create the new dataset
            const {createDataset} = this.props;
            createDataset(details)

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

    // Render function
    render = () => {

        // Get required props
        const {title, loading} = this.props;

        // Get state bindings
        const {
            dataset_id, name, author, description, variables,
            interval_start, interval_end, time_range, lookahead, step_size,
            exchange, currency_pair, sets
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
                                                label="Dataset ID" placeholder="Dataset ID" name="dataset_id"
                                                type="text"
                                                onChange={this.onChange}
                                                value={dataset_id}
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Dataset Name" placeholder="Name" name="name"
                                                type="text"
                                                onChange={this.onChange}
                                                value={name}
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
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Description" placeholder="Description" name="description"
                                                type="text"
                                                onChange={this.onChange}
                                                value={description}
                                            />
                                        </Grid.Column>
                                    </Grid.Row>
                                    <Grid.Row>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Exchange" placeholder="GDAX" name="exchange"
                                                type="text"
                                                onChange={this.onChange}
                                                value={exchange}
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Currency Pair" placeholder="BTC-USD" name="currency_pair"
                                                type="text"
                                                onChange={this.onChange}
                                                value={currency_pair}
                                            />
                                        </Grid.Column>
                                    </Grid.Row>
                                    <Grid.Row>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Sets" placeholder="{}" name="sets"
                                                type="text"
                                                onChange={this.onChange}
                                                value={sets}
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Variables" placeholder="price,future" name="variables"
                                                type="text"
                                                onChange={this.onChange}
                                                value={variables}
                                            />
                                        </Grid.Column>
                                    </Grid.Row>
                                    <Grid.Row>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Time Range (mins)" placeholder="120" name="time_range"
                                                type="number"
                                                onChange={this.onChange}
                                                value={time_range}
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Starting Time" placeholder="" name="interval_start"
                                                type="number"
                                                onChange={this.onChange}
                                                value={interval_start}
                                            />
                                        </Grid.Column>
                                    </Grid.Row>
                                    <Grid.Row>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Ending Time" placeholder="" name="interval_end"
                                                type="number"
                                                onChange={this.onChange}
                                                value={interval_end}
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Lookahead (mins)" placeholder="20" name="lookahead"
                                                type="number"
                                                onChange={this.onChange}
                                                value={lookahead}
                                            />
                                        </Grid.Column>
                                    </Grid.Row>
                                    <Grid.Row>
                                        <Grid.Column width={8}>
                                            <Form.Input
                                                fluid icon='lock' iconPosition='left'
                                                label="Step Size" placeholder="20" name="step_size"
                                                type="number"
                                                onChange={this.onChange}
                                                value={step_size}
                                            />
                                        </Grid.Column>
                                        <Grid.Column width={8}>
                                            <Form.Button fluid color='teal' size='large' type='submit'> Create
                                                Dataset </Form.Button>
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

DatasetForm.propTypes = {
    title: PropTypes.string.isRequired,
    loading: PropTypes.bool.isRequired,
    createDataset: PropTypes.func.isRequired,
    onError: PropTypes.func.isRequired,
};

export default DatasetForm;
