import React, {Component} from 'react';
import Footer from '../components/Footer';
import {
    Button,
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";

import { VictoryAxis, VictoryLine, VictoryChart, VictoryCursorContainer, VictoryTheme } from 'victory';

import PropTypes from "prop-types";


// import '../styles/DatasetDetails.scss'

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

            <Container>

                <Header id="ChartHeader">{dataset.name}</Header>

                <VictoryChart id="VictoryChart"
                              scale={{ x: "time" }}
                              style={{
                                  data: { stroke: "2px #c43a31" },
                                  parent: { border: "1px solid #ccc"},
                              }}
                              containerComponent={
                                  <VictoryCursorContainer
                                      cursorLabel={(d) => [d.x.toString(), d.y]}
                                  />
                              }
                >
                    <VictoryAxis label="Time" style={
                        {
                            axisLabel: { fontSize: 10, marginTop: '1em', },
                            tickLabels: { fontSize: 8 },
                        }
                    }/>
                    <VictoryAxis dependentAxis domain={[3548, 3551]} label="Price"
                                 style={{
                                     axisLabel: { fontSize: 10, paddingRight: '3em' },
                                     tickLabels: { fontSize: 8 },
                                 }
                    }/>
                    <VictoryLine interpolation="natural"
                                 data={data}
                                 x="time"
                                 y="price"
                                 style={{
                                     data: { stroke: "#c43a31", strokeWidth: 1 },
                                 }}
                    />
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
