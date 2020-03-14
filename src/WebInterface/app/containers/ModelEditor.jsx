import React, {Component} from 'react';
import {connect} from "react-redux";
import PropTypes from "prop-types";

import {
    Button,
    Container, Divider, Dropdown, Form, Grid,
    Header, Icon, Image, Input, List, Segment
} from "semantic-ui-react";

import {
    ModelCardsModeAction,
    ModelCreate,
    ModelUpdate,
    RefreshModels
} from "../actions/ModelActions";
import { DisplayErrorAction } from "../actions/UIActions";

import {
    ActivationTypes,
    LayerTypes,
    VariableTypes,
    VariableFunctionTypes, AlgorithmTypes
} from "../constants/ModelTypes";
import {ModelsTypes} from "../stores/PropTypes";

import ModelCanvas from "../components/ModelCanvas";

import '../styles/ModelEditor.scss'


class ModelEditor extends Component {

    DEFAULT_VARIABLE_TYPE = VariableTypes.INTEGER.value;
    DEFAULT_LAYER_TYPE = LayerTypes.DENSE.value;
    DEFAULT_ACTIVATION_TYPE = ActivationTypes.RELU.value;
    DEFAULT_RECURRENT_ACTIVATION = ActivationTypes.HARD_SIGMOID.value;
    DEFAULT_VARIABLE_FUNCTION = VariableFunctionTypes.INPUT.value;
    DEFAULT_DROPOUT_TYPE = LayerTypes.DROPOUT.types.REGULAR.value;
    DEFAULT_OPTIMIZATION_ALGORITHM = AlgorithmTypes.RMSPROP.value;

    //
    // Define initial state
    //
    state = {

        // Store layers and variables as they are eventually added
        layers: [],
        variables: [],

        // Model details state
        details: {
            model_id: "",
            author: "",
            input_units: undefined,
            output_units: undefined,
            optimization_algorithm: this.DEFAULT_OPTIMIZATION_ALGORITHM,
            learning_rate: 0.001,
            batch_size: 16,
        },

        // Temp state for UI
        temp: {

            // Variables temp state
            variable_name: '',
            variable_type: this.DEFAULT_VARIABLE_TYPE,
            variable_function: this.DEFAULT_VARIABLE_FUNCTION,
            variables: [],

            // Layer temp state
            activation_type: this.DEFAULT_ACTIVATION_TYPE,
            recurrent_activation: this.DEFAULT_RECURRENT_ACTIVATION,
            layer_type: this.DEFAULT_LAYER_TYPE,
            dropout_type: this.DEFAULT_DROPOUT_TYPE,
            dropout_rate: 0.5,
            units_multiplier: 2,
            l1_regularization: 0,
            l2_regularization: 0.5,
        },
    };

    //
    // On component mounting function
    //
    componentDidMount = () => {

        const {model} = this.props;
        const {details} = this.state;

        // If model provided
        if (model) {

            // Update state with provided details
            this.setState({
                layers: model.layers,
                variables: model.variables,
                details: Object.keys(model).filter((key => Object.keys(details)
                    .includes(key)))
                    .reduce((obj, key) => {
                        return {
                            ...obj,
                            [key]: model[key],
                        }
                    }, {}),
            });
        }
    };

    //
    // Adds a variable
    //
    addVariable = () => {

        // Get variable name, type, and function from state
        const {variable_name, variable_type, variable_function} = this.state.temp;

        // Make sure all values provided
        if (variable_name && variable_type && variable_function) {

            // Update state by adding it
            this.setState({

                // Reset temp input state
                temp: {
                    ...this.state.temp,
                    variable_name: '',
                    variable_type: this.DEFAULT_VARIABLE_TYPE,
                },

                // Add variable to state
                variables: [
                    ...this.state.variables,
                    {
                        variable_name,
                        variable_type,
                        variable_function,
                    },
                ]
            });
        }
    };

    //
    // Removes a variable
    //
    removeVariable = (index) => {

        // Get variables array from state
        const {variables} = this.state;

        // If index in variables
        if (index < variables.length) {

            // Delete by updating the state
            this.setState({
                variables: variables.filter((value, arrIndex) => {
                    return arrIndex !== index;
                }),
            });
        }
    };

    //
    // Adds a layer and refreshes canvas
    //
    addLayer = () => {

        // Get error dispatching function
        const {dispatchError} = this.props;

        // Get all possible inputs
        const {
            layer_type, activation_type, recurrent_activation,
            l1_regularization, l2_regularization, units_multiplier,
            dropout_rate, dropout_type,
        } = this.state.temp;

        if (!layer_type) dispatchError("Must specify layer type!");
        if (!activation_type) dispatchError("Must specify activation type!");

        // Define layer of nodes
        let layer = [];

        // For DENSE layers
        if (layer_type === LayerTypes.DENSE.value) {

            // Define base node
            const node = {
                type: layer_type,
                activation: activation_type,
            };

            if (l1_regularization) node.l1_regularization = l1_regularization;
            if (l2_regularization) node.l2_regularization = l2_regularization;

            // Add copies for each unit multiplier
            for (let i = 0; i < Number(units_multiplier); i++) {
                layer.push(node);
            }
        }

        // For DROPOUT layers
        else if (layer_type === LayerTypes.DROPOUT.value) {

            // Define base node
            const node = {
                type: layer_type,
                dropout_type,
            };

            // Add optional properties
            if (dropout_rate) node.dropout_rate = dropout_rate;

            const { layers } = this.state;
            const lastMultiplier = layers[layers.length-1].length;

            // Add copies for each unit multiplier
            for (let i = 0; i < lastMultiplier; i++) {
                layer.push(node);
            }

        // For LSTM layers
        } else if (layer_type === LayerTypes.LSTM.value) {

            // Define base node
            const node = {
                type: layer_type,
                activation: activation_type,
                recurrent_activation,
            };

            if (l1_regularization) node.l1_regularization = l1_regularization;
            if (l2_regularization) node.l2_regularization = l2_regularization;

            // Add copies for each unit multiplier
            for (let i = 0; i < Number(units_multiplier); i++) {
                layer.push(node);
            }


        // Unrecognized layer
        } else {
            dispatchError("Did not recognize layer type!");
            return;
        }

        // Update layers
        this.setState({
            layers: [...this.state.layers, layer]
        });
    };

    //
    // Removes one layer and refreshes canvas
    //
    deleteLayer = () => {
        this.setState({
            layers: this.state.layers.filter((layer, index, arr) => {
                if (arr.length - 1 !== index) return layer;
            })
        });
    };

    //
    // On temp ui change, update its state
    //
    onTempChange = (e, data = null) => {

        const {temp} = this.state;
        if (data && data.name) {
            // Update the state
            this.setState({
                temp: {
                    ...temp,
                    [data.name]: data.value,
                }
            });
        }
        // else if (e && e.target && e.target.name)
        //     this.setState({[e.target.name]: e.target.value});
    };

    //
    // // On modelDetails details changing, update modelDetails state
    //
    onModelChange = (e, data = null) => {

        const {details} = this.state;
        if (data && data.name) {
            this.setState({
                details: {
                    ...details,
                    [data.name]: data.value,
                }
            });
        }
        // } else if (e && e.target && e.target.name) {
        //     this.setState({[e.target.name]: e.target.value})
        // };
    };


    //
    // Determines whether ready to generate modelDetails
    //
    generateReady = () => {

        const {model_id, batch_size, optimization_algorithm, learning_rate, input_units, output_units} = this.state.details;
        const {layers, variables} = this.state;

        // Field existence check
        if (!(model_id)) return false;
        if (!(batch_size && input_units && output_units)) return false;
        if (!(optimization_algorithm && learning_rate && Number(learning_rate))) return false;
        if (!(Number(input_units) && Number(output_units))) return false;
        if (!(layers && layers.length > 0)) return false;

        // Variables check
        if (variables && variables.length > 1) {
            let outputDefined = false;
            let inputDefined = false;

            // Check for at least 1 in and 1 out
            variables.forEach((variable) => {
                if (variable.variable_function === "INPUT") inputDefined = true;
                else if (variable.variable_function === "OUTPUT") outputDefined = true;
            });

            // Assure in and out specified
            if (!(outputDefined && inputDefined)) return false;

            // Failed initial variables check
        } else return false;

        return true;

    };

    //
    // Generates the model by dispatching a POST request
    //
    generateModel = () => {

        // Check if ready to generate
        if (!this.generateReady()) return false;

        // Get model details
        const {
            model_id, learning_rate, optimization_algorithm,
            input_units, output_units, batch_size,
        } = this.state.details;

        const {layers, variables} = this.state;

        const model = {
            model_id,
            input_units,
            output_units,
            learning_rate,
            optimization_algorithm,
            batch_size,
            layers,
            variables,
        };

        const {
            create,
            dispatchCardsMode,
            dispatchCreateModel,
            dispatchUpdateModel,
            dispatchRefreshModels,
            dispatchError,
        } = this.props;

        // Create mode
        if (create) {
            dispatchCreateModel(model)
                .then(() => dispatchRefreshModels())
                .then(() => dispatchCardsMode())
                .catch((err) => dispatchError(err));

        // Edit mode specified
        } else {
            dispatchUpdateModel(model)
                .then(() => dispatchRefreshModels())
                .then(() => dispatchCardsMode())
                .catch((err) => dispatchError(err));
        }
    };

    //
    // Generate variables JSX to render
    //
    renderVariables = () => {

        // Define empty variables list
        let variablesList = [];

        // Get variables from state
        const {variables} = this.state;

        // If specified as array
        if (variables && variables.length) {

            // For each variable
            for (let i = 0; i < variables.length; i++) {

                // Append a new child for a variable
                variablesList.push(
                    <Form.Group>
                        <Form.Field name='variable_function' width={4} style={{display: 'flex', textAlign: 'center'}}>
                            <label style={{
                                alignSelf: 'center',
                                width: '100%'
                            }}>{VariableFunctionTypes[variables[i].variable_function].text}</label>
                        </Form.Field>
                        <Form.Input readOnly value={VariableTypes[variables[i].variable_type].text}
                                    name='variable_type' width={6}
                        />
                        <Form.Input readOnly editable={false} value={variables[i].variable_name}
                                    name={"variable_name"} width={6}
                        />
                        <div id="MiniVariableFormButtonDiv">
                            <Button size='mini' circular icon="remove" onClick={() => this.removeVariable(i)}
                                    id="MiniVariableFormButton"/>
                        </div>
                    </Form.Group>
                )
            }

        }

        return variablesList;

    };

    // Renders the container
    render = () => {

        const {details} = this.state;
        const {layers, variables} = this.state;

        // Load UI variable mappings
        const {
            layer_type, activation_type, recurrent_activation, units_multiplier,
            variable_name, variable_type, variable_function,
            dropout_rate, dropout_type, l1_regularization, l2_regularization,
        } = this.state.temp;

        return (
            <Grid divided style={{margin: '1em', marginBottom: '0'}}>
                <Grid.Row>

                    <Grid.Column width={11}>
                        <Segment>
                            <ModelCanvas width={1000} height={470} layers={layers} variables={variables}
                                         details={details}/>
                        </Segment>
                        <Segment>
                            <Form>
                                <Form.Group>

                                    <Form.Dropdown placeholder='Layer Type'
                                                   label='Layer Type'
                                                   fluid selection options={Object.values(LayerTypes)}
                                                   name='layer_type'
                                                   onChange={this.onTempChange}
                                                   value={layer_type}
                                                   width={4}
                                                   required
                                    />


                                    { // DENSE Layer
                                        layer_type === LayerTypes.DENSE.value ? (
                                            <Form.Group
                                                style={{width: '100%', marginBottom: '0.5em', marginRight: '0.5em'}}>
                                                <Form.Dropdown placeholder='Activation Type'
                                                               label='Activation Type'
                                                               fluid selection options={Object.values(ActivationTypes)}
                                                               name='activation_type'
                                                               value={activation_type}
                                                               onChange={this.onTempChange}
                                                               width={7}
                                                               required
                                                />
                                                <Form.Input label='Units Multiplier'
                                                            name='units_multiplier'
                                                            onChange={this.onTempChange}
                                                            value={units_multiplier}
                                                            width={3}
                                                            type='number'
                                                            required
                                                            min={0}
                                                            max={32}
                                                />
                                                <Form.Input label='L1 Regularization'
                                                            name='l1_regularization'
                                                            onChange={this.onTempChange}
                                                            value={l1_regularization}
                                                            width={3}
                                                            type='number'
                                                            min={0}
                                                            max={1}
                                                            step={0.01}
                                                />
                                                <Form.Input label='L2 Regularization'
                                                            name='l2_regularization'
                                                            onChange={this.onTempChange}
                                                            value={l2_regularization}
                                                            width={3}
                                                            type='number'
                                                            min={0}
                                                            max={1}
                                                            step={0.01}
                                                />
                                            </Form.Group>

                                            // Spatial Dropout or Dropout
                                        ) : layer_type === LayerTypes.DROPOUT.value || layer_type.substr(0, 15) === "SPATIAL_DROPOUT" ?
                                            (
                                                <Form.Group style={{width: '100%', marginBottom: '0.5em'}}>
                                                    <Form.Dropdown placeholder='Dropout Type'
                                                                   label='Dropout Type'
                                                                   fluid selection options={Object.values(LayerTypes.DROPOUT.types)}
                                                                   name='dropout_type'
                                                                   value={dropout_type}
                                                                   onChange={this.onTempChange}
                                                                   width={5}
                                                                   required
                                                    />
                                                    <Form.Input label='Dropout Rate'
                                                                name='dropout_rate'
                                                                onChange={this.onTempChange}
                                                                value={dropout_rate}
                                                                width={4}
                                                                type='number'
                                                                min={0}
                                                                max={1}
                                                                step={0.01}
                                                                required
                                                    />
                                                </Form.Group>

                                            // LSTM layer
                                            ) : layer_type === LayerTypes.LSTM.value ? (
                                                <Form.Group style={{width: '100%', marginBottom: '0.5em'}}>
                                                    <Form.Dropdown placeholder='Activation'
                                                                   label='Activation Type'
                                                                   fluid selection options={Object.values(ActivationTypes)}
                                                                   name='activation_type'
                                                                   value={activation_type}
                                                                   onChange={this.onTempChange}
                                                                   width={5}
                                                                   required
                                                    />
                                                    <Form.Dropdown placeholder='Recurrent Activation'
                                                                   label='Recurrent Activation'
                                                                   fluid selection options={Object.values(ActivationTypes)}
                                                                   name='recurrent_activation'
                                                                   value={recurrent_activation}
                                                                   onChange={this.onTempChange}
                                                                   width={5}
                                                                   required
                                                    />
                                                    <Form.Input label='Units Multiplier'
                                                                name='units_multiplier'
                                                                onChange={this.onTempChange}
                                                                value={units_multiplier}
                                                                width={2}
                                                                type='number'
                                                                required
                                                                min={0}
                                                                max={32}
                                                    />
                                                    <Form.Input label='L1 Regularization'
                                                                name='l1_regularization'
                                                                onChange={this.onTempChange}
                                                                value={l1_regularization}
                                                                width={2}
                                                                type='number'
                                                                min={0}
                                                                max={1}
                                                                step={0.01}
                                                    />
                                                    <Form.Input label='L2 Regularization'
                                                                name='l2_regularization'
                                                                onChange={this.onTempChange}
                                                                value={l2_regularization}
                                                                width={2}
                                                                type='number'
                                                                min={0}
                                                                max={1}
                                                                step={0.01}
                                                    />
                                                </Form.Group>

                                            ) : (null)
                                    }
                                </Form.Group>
                                <Form.Group>
                                    <Form.Button onClick={() => this.addLayer()} width={8}
                                                 style={{width: '100%'}}>Add</Form.Button>
                                    <Form.Button onClick={() => this.deleteLayer()} width={8}
                                                 style={{width: '100%'}}>Delete</Form.Button>
                                </Form.Group>
                            </Form>
                        </Segment>
                    </Grid.Column>


                    <Grid.Column width={5}>
                        <Segment style={{height: '100%', textAlign: 'center'}}>
                            <Header id="EditorHeader">
                                Model Editor
                            </Header>
                            <Segment style={{textAlign: 'left'}}>
                                <Grid divided>
                                    <Grid.Row>
                                        <Grid.Column width={5} style={{textAlign: 'center'}}>
                                            <Header size='small'>Model Details</Header>
                                            <Divider/>
                                            <Form>
                                                <Form.Input label='Model Name' value={details.model_id}
                                                            name="model_id" onChange={this.onModelChange}/>

                                                <Header size='tiny'>Units</Header>

                                                <Form.Group>
                                                    <Form.Input label='Input' value={details.input_units}
                                                                name="input_units" width={8}
                                                                onChange={this.onModelChange}
                                                    />
                                                    <Form.Input label='Output' value={details.output_units}
                                                                name='output_units' width={8}
                                                                onChange={this.onModelChange}
                                                    />
                                                </Form.Group>

                                                <Form.Group>
                                                    <Form.Input label='Batch Size' value={details.batch_size}
                                                                name="batch_size" width={16}
                                                                onChange={this.onModelChange}
                                                    />
                                                </Form.Group>

                                            </Form>
                                        </Grid.Column>
                                        <Grid.Column width={11} style={{textAlign: 'center'}}>

                                            <Header size='small'>Optimization</Header>
                                            <Divider clearing/>
                                            <Form>
                                                <Form.Group>
                                                    <Form.Dropdown label='Optimization Algorithm'
                                                                   fluid selection
                                                                   options={Object.values(AlgorithmTypes)}
                                                                   name='optimization_algorithm'
                                                                   onChange={this.onModelChange}
                                                                   value={details.optimization_algorithm}
                                                                   required
                                                                   width={11}/>

                                                    <Form.Input label='Learning Rate'
                                                                name='learning_rate'
                                                                onChange={this.onModelChange}
                                                                value={details.learning_rate}
                                                                width={5}
                                                                type='number'
                                                                min={0}
                                                                max={1}
                                                                step={0.001}
                                                                required/>
                                                </Form.Group>
                                            </Form>

                                            <Header size='small'>Variables</Header>
                                            <Divider clearing/>
                                            <Form>
                                                <Form onSubmit={this.addVariable}>
                                                    <Form.Group>
                                                        <Form.Dropdown label='I/O'
                                                                       fluid selection
                                                                       options={Object.values(VariableFunctionTypes)}
                                                                       name='variable_function'
                                                                       onChange={this.onTempChange}
                                                                       value={variable_function}
                                                                       required
                                                        />
                                                        <Form.Dropdown label='Type'
                                                                       fluid selection
                                                                       options={Object.values(VariableTypes)}
                                                                       name='variable_type'
                                                                       onChange={this.onTempChange}
                                                                       value={variable_type}
                                                                       required
                                                        />
                                                        <Form.Input label='Name' value={variable_name}
                                                                    name='variable_name' width={6}
                                                                    placeholder='Name'
                                                                    onChange={this.onTempChange}
                                                                    required
                                                        />
                                                        <div id="MiniVariableFormButtonDiv">
                                                            <Button size="mini" submit circular icon="plus"
                                                                    id="MiniVariableFormButton"/>
                                                        </div>
                                                    </Form.Group>
                                                </Form>

                                                {this.renderVariables()}

                                            </Form>
                                        </Grid.Column>
                                    </Grid.Row>
                                </Grid>
                            </Segment>
                            <Segment>
                               <Form onSubmit={this.generateModel}>
                                   <Form.Button inverted disabled={!this.generateReady()} color='green'
                                                style={{width: '100%'}}>
                                       {this.props.create ? "Generate Model" : "Save Changes to Model"}
                                   </Form.Button>
                               </Form>
                            </Segment>
                        </Segment>
                    </Grid.Column>
                </Grid.Row>
            </Grid>
        );
    }
}

ModelEditor.propTypes = {
    create: PropTypes.bool,     // create mode
    model: ModelsTypes.model    // model to edit
};


// Maps the state to properties
const mapStateToProps = state => {
    return {}
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
    dispatchError: DisplayErrorAction,
    dispatchCreateModel: ModelCreate,
    dispatchUpdateModel: ModelUpdate,
    dispatchCardsMode: ModelCardsModeAction,
    dispatchRefreshModels: RefreshModels,
};

export default connect(
    mapStateToProps,
    mapDispatchToProps)
(ModelEditor);
