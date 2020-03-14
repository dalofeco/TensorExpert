import React, {Component} from 'react';
import {
    Container, Grid
} from "semantic-ui-react";
import PropTypes from "prop-types";


class CardsView extends Component {

    // Generates the cards from datasets and hooks callback onto each
    generateCards = () => {

        // Get datasets, clicked and selected function
        const {data, cardClicked, cardSelected, CardType} = this.props;
        let cards = [];
        let rowChildren = [];

        // Make sure datasets specified
        if (data) {

            let i = 0;

            // Iterate through ids in datasets
            for (const id in data) {
                if (data.hasOwnProperty(id)) {

                    // On even numbers
                    if ((i % 3) === 0) {

                        // If not first add row to cards
                        if (i !== 0) {
                            cards.push(<Grid.Row>{rowChildren}</Grid.Row>)
                        }

                        rowChildren = [];
                    }

                    rowChildren.push(
                        <Grid.Column width='5' style={{paddingBottom: '0.1em'}}>
                            <CardType data={data[id]}
                                      cardClicked={cardClicked}
                                      cardSelected={cardSelected}
                            />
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

        return (
            <Grid style={{width: '100%'}}>
                {this.generateCards()}
            </Grid>
        );
    }
}

CardsView.propTypes = {
    cardClicked: PropTypes.func.isRequired,
    cardSelected: PropTypes.func.isRequired,
    CardType: PropTypes.object.isRequired,
    data: PropTypes.object.isRequired,
};


export default CardsView;
