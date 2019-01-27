import { Card, Icon, Image } from "semantic-ui-react";
import React from "react";
import PropTypes from "prop-types";

import '../styles/DatasetCard.scss';

const DatasetCard = ({ dataset, cardClicked }) => {
    return (
        <Card id="DatasetSummaryCard">
            <Image src={'/img/logo.png'} />
            <Card.Content>
                <Card.Header onClick={() => cardClicked(dataset.id)}>{dataset.name}</Card.Header>
                <Card.Meta>
                    <span className='date'>{dataset.date}</span>
                </Card.Meta>
                <Card.Description>
                    {dataset.description}
                </Card.Description>
            </Card.Content>
            <Card.Content extra>
                <a>
                    <Icon name='user'/>
                    Created by {dataset.author}
                </a>
            </Card.Content>
        </Card>
    );
};

DatasetCard.propTypes = {
    cardClicked: PropTypes.func.isRequired,
    dataset: PropTypes.objectOf(
        PropTypes.shape({
            name: PropTypes.string,
            author: PropTypes.string,
            description: PropTypes.string,
            date: PropTypes.string,
            vars: PropTypes.arrayOf(PropTypes.string),
            id: PropTypes.string,
            size: PropTypes.string,
        })
    ).isRequired,

};

export default DatasetCard;
