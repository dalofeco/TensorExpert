import React , { Component } from 'react';
import PropTypes from 'prop-types';
import { ModelsTypes } from "../stores/PropTypes";


class ModelCanvas extends Component {

    // Define a margin for the canvas
    margin = 0.025;

    //
    // Redraw the layers on update
    //
    componentDidUpdate(prevProps, prevState, snapshot) {
        this.clear();
        this.drawLayers();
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

        const { layers } = this.props;
        const numLayers = layers.length;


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
        for (const i in layers) {

            // Calculate the new x value
            const x = minX + (i * width);
            const {ends, starts} = this.drawLayer(layers[i], x, minY, width, height);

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

        // Draw DROPOUT details
        if (node.type === 'DROPOUT') {

            // Draw specific dropout type
            if (node.dropout_type !== 'DROPOUT') {
                // Activation Function
                ctx.font = "1rem Verdana";
                ctx.fillStyle = "green";
                ctx.fillText(node.dropout_type, x, y - 30);
            }

            // Dropout Rate
            ctx.font = "1rem Verdana";
            ctx.fillStyle = "blue";
            ctx.fillText(node.dropout_rate, x, y + 20);


        // Draw DENSE details
        } else if (node.type === 'DENSE') {

            // Activation Function
            ctx.font = "1rem Verdana";
            ctx.fillStyle = "blue";
            ctx.fillText(node.activation, x, y + 20);

            // Regularization if present
            if (node.l1_regularization && node.l1_regularization !== 0
                && node.l2_regularization && node.l2_regularization !== 0) {
                ctx.font = "1rem Verdana";
                ctx.fillStyle = "green";
                const msg = "L1: " + node.l1_regularization.toString() + "; L2: " + node.l2_regularization.toString();
                ctx.fillText(msg, x, y - 30);
            } else if (node.l2_regularization && node.l2_regularization !== 0) {
                ctx.font = "1rem Verdana";
                ctx.fillStyle = "green";
                ctx.fillText("L2: " + node.l2_regularization.toString(), x, y - 30);
            } else if (node.l1_regularization && node.l1_regularization !== 0) {
                ctx.font = "1rem Verdana";
                ctx.fillStyle = "green";
                ctx.fillText("L1: " + node.l1_regularization.toString(), x, y - 30);
            }
        }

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
    // Convert any relative (x%, y%) based coordinate to canvas coordinate
    //
    relativePosition = (x, y) => {

        const {canvas} = this.refs;

        const newX = (x / 100) * canvas.width;
        const newY = (y / 100) * canvas.height;

        return {x: newX, y: newY}
    };


    // Render a canvas onto screen with specified props
    render = () => {
        const { width, height } = this.props;
        return (<canvas width={width} height={height} ref="canvas" style={{width: "100%", height: "100%"}}/>)
    };


}

ModelCanvas.propTypes = {
    width: PropTypes.number.isRequired,
    height: PropTypes.number.isRequired,
    layers: PropTypes.object.isRequired,
    variables: PropTypes.object.isRequired,
    details: PropTypes.object.isRequired,
};

export default ModelCanvas;
