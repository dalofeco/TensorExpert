import React, {Component} from 'react';
import Footer from '../components/Footer';
import {
    Button,
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";

import { VictoryLine, VictoryChart, VictoryTheme } from 'victory';

import PropTypes from "prop-types";


class DatasetDetails extends Component {

    processDataset = (dataset) => {

        const { data } = dataset;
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

        const { dataset, goBack } = this.props;

        const data = this.processDataset(dataset);

        return (

            <Container style={{marginTop: '6em', paddingLeft: '6em'}}>

                <Header>{dataset.name}</Header>

                <VictoryChart theme={VictoryTheme.material} scale={{ x: "time" }}>
                    <VictoryLine data={data} x="time" y="price"/>
                </VictoryChart>

                <Button onClick={goBack}>Go Back</Button>

            </Container>
        );
    }
}

DatasetDetails.propTypes = {
    dataset: PropTypes.objectOf(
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
    goBack: PropTypes.func.isRequired,
};

export default DatasetDetails;
