import {Card, Checkbox, Icon, Image} from "semantic-ui-react";
import React from "react";
import PropTypes from "prop-types";

import '../styles/DatasetCard.scss';

const DatasetCard = ({ data, cardClicked, cardSelected }) => {
    return (
        <Card id="DatasetSummaryCard" >
            <Image src={'/img/logo.png'} />
            <Card.Content>
                <Card.Header onClick={() => cardClicked(data.dataset_id)}>
                    {data.name}
                </Card.Header>
                <Card.Meta>
                    <span className='date'>{data.date}</span>
                </Card.Meta>
                <Card.Description>
                    {data.description}
                </Card.Description>
            </Card.Content>
            <Card.Content extra>
                <a>
                    <Icon name='user'/>
                    Created by {data.author}
                </a>
            </Card.Content>
            <Card.Content>
                <Checkbox label="Select" onClick={() => cardSelected(data.dataset_id)}/>
            </Card.Content>
        </Card>
    );
};

DatasetCard.propTypes = {
    cardClicked: PropTypes.func.isRequired,
    cardSelected: PropTypes.func.isRequired,
    data: PropTypes.objectOf(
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
