import React, {Component} from 'react';
import {
    Button,
    Container, Divider, Dropdown, Form, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";


import PropTypes from "prop-types";

// import '../styles/ModelEditor.scss'

class ModelEditor extends Component {


    // Define initial state
    //
    state = {
        author: "",
        units: 0,
        layer_type: "",
        dense_multiplier: 2,
        units_multiplier: 2,
    };

    // Define layer types
    layerTypes = [{
        text: 'Dense',
        value: 'DENSE',
    }, {
        text: 'Dropout',
        value: 'DROPOUT',
    }];

    // Define layers store
    layers = [];

    // Define a margin for the canvas
    margin = 0.025;

    componentDidMount = () => {
        const { model } = this.props;
        this.setState({
            ...this.state,
            ...model,
        })
    }

    //
    // Adds a layer and refreshes canvas
    //
    addLayer = () => {

        const layer = this.state.layer_type;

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

        // Set drawing optons
        ctx.font = "2em Verdana";
        ctx.fillStyle = "black";
        ctx.textAlign = "center";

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

        // For each layer
        for (const i in this.layers) {

            // Calculate the new x value
            const x = minX + (i * width);
            this.drawLayer(this.layers[i], x, minY, width, height);

        }
    };

    //
    // Draws a specific layer
    //
    drawLayer = (layer, _xMin, _yMin, _xRange, _yRange) => {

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

        // Create the title
        const titleY = yMin + (0.1 * yRange);
        const titleX = xMin + (0.5 * xRange);
        ctx.fillText(layer, titleX, titleY, xRange / 2);

        // Create a rect outline for it
        const titleRectHeight = (titleY - yMin) + (0.05 * yRange);
        ctx.strokeRect(xMin, yMin, xRange, titleRectHeight);

        // Create the layer box
        const rectHeight = yRange - titleRectHeight;
        const rectY = yMin + titleRectHeight;
        ctx.strokeRect(xMin, rectY, xRange, rectHeight);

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


    onChange = (e, data=null) => {
        if (data && data.name && data.value)
            this.setState({[data.name]: data.value});
        else if (e && e.target && e.target.name && e.target.value)
            this.setState({[e.target.name]: e.target.value});
    };

    // Renders the container
    render = () => {

        const {model} = this.props;

        const { author, units, dense_multiplier, units_multiplier, layer_type, variables } = this.state;

        return (
            <Grid divided style={{margin: '1em'}}>
                <Grid.Row>

                    <Grid.Column width={12}>
                        <Segment>
                            <canvas width={2000} height={750} ref="canvas" style={{width: "100%", height: "100%"}}/>
                        </Segment>
                    </Grid.Column>


                    <Grid.Column width={4}>
                        <Segment style={{height: '100%'}}>
                            <Header id="EditorHeader">
                                {model.name}
                            </Header>
                            <Segment>
                                <Form>
                                    <Form.Input label='Author' value={author}
                                                name="author" onChange={this.onChange}/>

                                    <Form.Group>
                                        <Form.Input label='Units' value={units}
                                                    name="units" width={8}
                                                    onChange={this.onChange}
                                        />
                                        <Form.Input label='Dense Multiplier' value={dense_multiplier}
                                                    name='dense_multiplier' width={8}
                                                    onChange={this.onChange}
                                        />
                                        <Form.Input label='Variables' value={variables}
                                                    name='variables' width={8}
                                                    onChange={this.onChange}
                                        />
                                    </Form.Group>
                                </Form>
                            </Segment>
                            <Segment>
                                <Form>
                                    <Form.Group>
                                        <Form.Input label='Units Multiplier'
                                                    name='units_multiplier'
                                                    onChange={this.onChange}
                                                    valuee={units_multiplier}
                                        />
                                    </Form.Group>
                                    <Form.Group>
                                        <Form.Dropdown placeholder='Select Layer Type'
                                                       fluid selection options={this.layerTypes}
                                                       name='layer_type'
                                                       onChange={this.onChange}
                                                       value={layer_type}
                                        />
                                    </Form.Group>
                                    <Form.Group>
                                        <Form.Button onClick={() => this.addLayer()}>Add</Form.Button>
                                        <Form.Button onClick={() => this.deleteLayer()}>Delete</Form.Button>
                                    </Form.Group>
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
            id: PropTypes.string,
            dense_multiplier: PropTypes.number,
            units: PropTypes.number,
            dataset_id: PropTypes.string,
        })
    ).isRequired,
};

export default ModelEditor;
