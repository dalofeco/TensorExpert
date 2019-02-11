import React, {Component} from 'react';
import {connect} from "react-redux";
import PropTypes from "prop-types";

import {
    Button,
    Container, Divider, Dropdown, Form, Grid,
    Header, Icon, Image, Input, List, Segment
} from "semantic-ui-react";

import {DisplayErrorAction} from "../actions/UIActions";
import {ModelCardsModeAction, ModelCreate, ModelsRefresh} from "../actions/ModelActions";

import {
    ActivationTypes,
    LayerTypes,
    VariableTypes,
    VariableFunctionTypes
} from "../constants/ModelTypes";

import '../styles/ModelEditor.scss'


class ModelEditor extends Component {

    DEFAULT_VARIABLE_TYPE = "INTEGER";
    DEFAULT_LAYER_TYPE = "DENSE";
    DEFAULT_ACTIVATION_TYPE = "RELU";
    DEFAULT_VARIABLE_FUNCTION = "INPUT";

    //
    // Define initial state
    //
    state = {
        variable_name: '',
        variable_type: this.DEFAULT_VARIABLE_TYPE,
        variable_function: this.DEFAULT_VARIABLE_FUNCTION,
        activation_type: this.DEFAULT_ACTIVATION_TYPE,
        layer_type: this.DEFAULT_LAYER_TYPE,
        layer_parameter: 0.5,
        units_multiplier: 2,
        variables: [],
        name: "",
        author: "",
        description: "",
        date: "",
        id: "",
        input_units: 110,
        output_units: 110,
        dataset_id: "",
    };

    //
    // Define layers internal store
    //
    layers = [];

    // Define a margin for the canvas
    margin = 0.025;

    //
    // On component mounting function
    //
    componentDidMount = () => {
        const {model} = this.props;
        this.setState({
            ...this.state,
            ...model,
        })
    };

    //
    // Adds a variable
    //
    addVariable = () => {

        // Get variable name and type from state
        const {variable_name, variable_type, variable_function} = this.state;

        // Make sure both values provided
        if (variable_name && variable_type && variable_function) {

            // Update state by adding it
            this.setState({
                ...this.state,
                variable_name: '',
                variable_type: this.DEFAULT_VARIABLE_TYPE,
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
                ...this.state,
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

        const {layer_type, activation_type, units_multiplier, layer_parameter} = this.state;

        // Define layer of nodes
        let layer = [];

        // Define base node
        const node = {
            type: layer_type,
            activation: activation_type,
            parameter: layer_parameter,
        };


        // For dense values, use unit multiplier
        if (layer_type === LayerTypes.DENSE.value) {

            // Add copies for each unit multiplier
            for (let i = 0; i < Number(units_multiplier); i++) {
                layer.push(node);
            }

        // Only add one node for the rest
        } else {
            layer.push(node)
        }

        // Update layers
        this.layers = [...this.layers, layer];
        this.refreshCanvas();
    };

    //
    // Removes one layer and refreshes canvas
    //
    deleteLayer = () => {
        this.layers.pop();
        this.refreshCanvas();
    };


    //
    // Clears the canvas
    //
    clear = () => {
        const {canvas} = this.refs;
        const ctx = canvas.getContext("2d");
        ctx.clearRect(0, 0, canvas.width, canvas.height);
    };

    //
    // Draws all layers
    //
    drawLayers = () => {
        const {canvas} = this.refs;
        const ctx = canvas.getContext("2d");

        const numLayers = this.layers.length;


        // Get ranges for X and Y including a margin
        const minX = canvas.width * this.margin;
        const minY = canvas.height * this.margin;
        const maxX = canvas.width - minX;
        const maxY = canvas.height - minY;
        const rangeX = maxX - minX;
        const rangeY = maxY - minY;

        // Height is fixed but width depends on total num of layers
        const height = (canvas.height) * (1 - (2 * this.margin));
        const width = (rangeX / numLayers) * (1 - (2 * this.margin));

        let lineEnds = null;

        // For each layer
        for (const i in this.layers) {

            // Calculate the new x value
            const x = minX + (i * width);
            const {ends, starts} = this.drawLayer(this.layers[i], x, minY, width, height);

            // If previous line ends and current starts supplied...
            if (starts && lineEnds) {

                // For each line starting point
                starts.forEach((startPoint) => {

                    // For each ends ending point
                    lineEnds.forEach((endPoint) => {

                        // Draw a line connecting them
                        ctx.beginPath();
                        ctx.moveTo(startPoint[0], startPoint[1]);
                        ctx.lineTo(endPoint[0], endPoint[1]);
                        ctx.stroke();

                    });

                });
            }

            // Remember the starting points for next iteration
            lineEnds = [...ends];
        }
    };

    //
    // Draws a specific layer
    //
    drawLayer = (layer, _xMin, _yMin, _xRange, _yRange) => {

        // Get canvas and context
        const {canvas} = this.refs;
        const ctx = canvas.getContext("2d");

        // Calculate margins
        const xMargin = _xRange * this.margin;
        const yMargin = _yRange * this.margin;

        // Calculate ranges including margin
        const xMin = _xMin + xMargin;
        const yMin = _yMin + yMargin;
        const xMax = _xMin + _xRange - xMargin;
        const yMax = _yMin + _yRange - yMargin;
        const xRange = xMax - xMin;
        const yRange = yMax - yMin;

        // Calculate node constant coordinates
        const numNodes = layer.length;
        const nodeYRange = (yRange / numNodes);

        let connectorStarts = [];
        let connectorEnds = [];

        // Iterate through layer's nodes
        for (let i = 0; i < numNodes; i++) {

            // Define y start for node
            const nodeY = yMin + (i * nodeYRange);

            // Draw specific node
            const {end, start} = this.drawNode(layer[i], xMin, nodeY, xRange, nodeYRange);

            // Add the point where the connectors would end and start for next iteration
            connectorEnds.push(end);
            connectorStarts.push(start);

        }

        return {ends: connectorEnds, starts: connectorStarts}

    };


    //
    // Draws a specific node
    //
    drawNode = (node, _xMin, _yMin, _xRange, _yRange) => {

        const {canvas} = this.refs;
        const ctx = canvas.getContext("2d");

        // Calculate y coordinate for node center
        const x = (_xMin + _xRange / 2);
        const y = (_yMin + (_yRange / 2));
        const xRange = _xRange * (1 - 2 * this.margin);
        const yRange = _yRange * (1 - 2 * this.margin);


        // Set drawing optons
        ctx.textAlign = "center";

        // Node Type Text
        ctx.font = "2rem Verdana";
        ctx.fillStyle = "black";
        ctx.fillText(node.type, x, y, xRange / 2);

        // Activation Function
        ctx.font = "1rem Verdana";
        ctx.fillStyle = "blue";
        ctx.fillText(node.activation, x, y + 30);

        // Calculate the radius for node
        const radius = Math.min(xRange / 2, yRange / 2);

        // Draw the circular node
        ctx.fillStyle = "black";
        ctx.beginPath();
        ctx.arc(x, y, radius, 0, 2 * Math.PI);
        ctx.stroke();

        // Calculate where connectors should start
        const connectorStart = [x - radius, y];
        const connectorEnd = [x + radius, y];

        return {end: connectorEnd, start: connectorStart}
    };

    //
    // Refreshes the canvas
    //
    refreshCanvas = () => {
        this.clear();
        this.drawLayers();
    };

    //
    // Convert any relative (x%, y%) based coordinate to canvas corodinate
    //
    relativePosition = (x, y) => {

        const {canvas} = this.refs;

        const newX = (x / 100) * canvas.width;
        const newY = (y / 100) * canvas.height;

        return {x: newX, y: newY}
    };


    onChange = (e, data = null) => {
        if (data && data.name)
            this.setState({[data.name]: data.value});
        else if (e && e.target && e.target.name)
            this.setState({[e.target.name]: e.target.value});
    };

    // Generate variables JSX to render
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
                            }}>{VariableFunctionTypes[variables[i].variable_function].fullText}</label>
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

    //
    // Determines whether ready to generate model
    //
    generateReady = () => {

        const {
            author, input_units, output_units, variables
        } = this.state;

        // Field existence check
        if (!(author && input_units && output_units)) return false;
        if (!(Number(input_units) && Number(output_units))) return false;
        if (!(this.layers && this.layers.length > 0)) return false;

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
    // gener
    //
    onGenerateClick = () => {

        // Check if ready to generate
        if (!this.generateReady()) return false;

        const {author, input_units, output_units, variables} = this.state;
        const {layers} = this;

        const modelDetails = {
            modelID: 'SuperModel',
            name: 'SuperModel',
            author,
            input_units,
            output_units,
            layers,
            variables,
        };

        const {
            dispatchCardsMode,
            dispatchCreateModel,
            dispatchRefreshModels,
            dispatchErrorMessage
        } = this.props;

        dispatchCreateModel(modelDetails)
            .then(() => dispatchRefreshModels())
            .then(() => dispatchCardsMode())
            .catch((err) => dispatchErrorMessage(err));

    };

    // Renders the container
    render = () => {

        const {model} = this.props;

        const {
            author, activation_type, input_units, output_units, variable_function,
            units_multiplier, layer_type, variable_name, variable_type, layer_parameter
        } = this.state;

        return (
            <Grid divided style={{margin: '1em', marginBottom: '0'}}>
                <Grid.Row>

                    <Grid.Column width={11}>
                        <Segment>
                            <canvas width={1000} height={480} ref="canvas" style={{width: "100%", height: "100%"}}/>
                        </Segment>
                        <Segment>
                            <Form>
                                <Form.Group>

                                    <Form.Dropdown placeholder='Layer Type'
                                                   label='Layer Type'
                                                   fluid selection options={Object.values(LayerTypes)}
                                                   name='layer_type'
                                                   onChange={this.onChange}
                                                   value={layer_type}
                                                   width={7}
                                    />
                                    <Form.Dropdown placeholder='Activation Type'
                                                   label='Activation Type'
                                                   fluid selection options={Object.values(ActivationTypes)}
                                                   name='activation_type'
                                                   onChange={this.onChange}
                                                   value={activation_type}
                                                   width={7}
                                    />

                                    {layer_type === "DROPOUT" ? (
                                        <Form.Input label='Dropout Rate'
                                                    name='layer_parameter'
                                                    onChange={this.onChange}
                                                    value={layer_parameter}
                                                    width={2}
                                                    type='number'
                                        />
                                    ) : (
                                        <Form.Input label='Units Multiplier'
                                                    name='units_multiplier'
                                                    onChange={this.onChange}
                                                    value={units_multiplier}
                                                    width={2}
                                                    type='number'
                                        />
                                    )}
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
                                {model.name}
                            </Header>
                            <Segment style={{textAlign: 'left'}}>
                                <Grid divided>
                                    <Grid.Row>
                                        <Grid.Column width={5} style={{textAlign: 'center'}}>
                                            <Header size='small'>Model Details</Header>
                                            <Divider/>
                                            <Form>
                                                <Form.Input label='Author' value={author}
                                                            name="author" onChange={this.onChange}/>

                                                <Header size='tiny'>Units</Header>

                                                <Form.Group>
                                                    <Form.Input label='Input' value={input_units}
                                                                name="input_units" width={8}
                                                                onChange={this.onChange}
                                                    />
                                                    <Form.Input label='Output' value={output_units}
                                                                name='output_units' width={8}
                                                                onChange={this.onChange}
                                                    />
                                                </Form.Group>
                                            </Form>
                                        </Grid.Column>
                                        <Grid.Column width={11} style={{textAlign: 'center'}}>
                                            <Header size='small'>Variables</Header>
                                            <Divider clearing/>
                                            <Form>
                                                <Form onSubmit={this.addVariable}>
                                                    <Form.Group>
                                                        <Form.Dropdown label='I/O'
                                                                       fluid selection
                                                                       options={Object.values(VariableFunctionTypes)}
                                                                       name='variable_function'
                                                                       onChange={this.onChange}
                                                                       value={variable_function}
                                                        />
                                                        <Form.Dropdown label='Type'
                                                                       fluid selection
                                                                       options={Object.values(VariableTypes)}
                                                                       name='variable_type'
                                                                       onChange={this.onChange}
                                                                       value={variable_type}
                                                        />
                                                        <Form.Input label='Name' value={variable_name}
                                                                    name='variable_name' width={6}
                                                                    placeholder='Name'
                                                                    onChange={this.onChange}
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
                                <Form onSubmit={this.onGenerateClick}>
                                    <Form.Button inverted disabled={!this.generateReady()} color='green'
                                                 style={{width: '100%'}}>Generate Model</Form.Button>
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
    model: PropTypes.objectOf(
        PropTypes.shape({
            name: PropTypes.string,
            author: PropTypes.string,
            description: PropTypes.string,
            date: PropTypes.string,
            variables: PropTypes.arrayOf(PropTypes.string),
            modelID: PropTypes.string,
            dense_multiplier: PropTypes.number,
            input_units: PropTypes.number,
            activation_type: PropTypes.string,
        })
    ).isRequired,
};


// Maps the state to properties
const mapStateToProps = state => {
    return {}
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
    dispatchErrorMessage: DisplayErrorAction,
    dispatchCreateModel: ModelCreate,
    dispatchCardsMode: ModelCardsModeAction,
    dispatchRefreshModels: ModelsRefresh,
};

export default connect(
    mapStateToProps,
    mapDispatchToProps)
(ModelEditor);
