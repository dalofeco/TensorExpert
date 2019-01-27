import React, {Component} from 'react';
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";
import DatasetCard from "./DatasetCard";
import PropTypes from "prop-types";

class DatasetCards extends Component {

    // Generates the cards from datasets and hooks callback onto each
    generateCards = (datasets, cardClicked) => {

        let cards = [];
        let rowChildren = [];

        if (datasets) {

            let i = 0;
            for (const datasetID in datasets) {
                if (datasets.hasOwnProperty(datasetID)) {

                    // On even numbers
                    if ((i % 2) === 0) {

                        // If not first add row to cards
                        if (i !== 0) {
                            cards.push(<Grid.Row>{rowChildren}</Grid.Row>)
                        }

                        rowChildren = [];
                    }

                    rowChildren.push(
                        <Grid.Column width='8'>
                            <DatasetCard dataset={datasets[datasetID]} cardClicked={cardClicked}/>
                        </Grid.Column>
                    );

                    i++;
                }
            }
        }

        // Add last one if not added already
        if (rowChildren.length !== 0) {
            cards.push(<Grid.Row>{rowChildren}</Grid.Row>)
        }

        return cards;
    };

    render = () => {

        const {datasets, cardClicked} = this.props;

        return (
            <Container style={{marginTop: '6em', paddingLeft: '6em'}}>
                <Grid>
                    {this.generateCards(datasets, cardClicked)}
                </Grid>
            </Container>
        );
    }
}

DatasetCards.propTypes = {
    cardClicked: PropTypes.func.isRequired,
    datasets: PropTypes.object.isRequired,
};


export default DatasetCards;
