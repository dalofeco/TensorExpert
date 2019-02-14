import React, {Component} from 'react';
import {
    Button,
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";

import { VictoryAxis, VictoryLine, VictoryChart, VictoryCursorContainer, VictoryTheme } from 'victory';

import PropTypes from "prop-types";

// import '../styles/ModelDetails.scss'

class ModelDetails extends Component {

    processModel = (model) => {

        const { data } = model;
        let processedData = [];

        for (let i = 0; i < data.length; i++) {
            processedData.push({
                time: new Date(data[i]['time'] * 1000),
                price: data[i]['price'],
            });
        }

        return processedData;

    };

    // Renders the container
    render = () => {

        const { model } = this.props;

        const data = this.processModel(model);

        return (

            <Container>
                <Header id="ChartHeader">{model.name}</Header>
            </Container>
        );
    }
}

ModelDetails.propTypes = {
    model: PropTypes.objectOf(
        PropTypes.shape({
            name: PropTypes.string,
            author: PropTypes.string,
            description: PropTypes.string,
            date: PropTypes.string,
            vars: PropTypes.arrayOf(PropTypes.string),
            id: PropTypes.string,
            size: PropTypes.string,
            data: PropTypes.object,
        })
    ).isRequired,
};

export default ModelDetails;
