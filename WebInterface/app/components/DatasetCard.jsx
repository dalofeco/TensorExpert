import React from "react";
import PropTypes from "prop-types";
import {Card, Checkbox, Icon, Image, Segment} from "semantic-ui-react";


import '../styles/DatasetCard.scss';

const DatasetCard = ({compact, data, cardClicked, cardSelected}) => {
    return (
        <Card fluid id="DatasetSummaryCard">
            {!compact ? (
                <Image src={'/img/logo.png'}/>
                ) : ([])
            }
            <Card.Content style={{textAlign: 'center'}}>
                <Card.Header onClick={() => cardClicked(data.dataset_id)}>
                    {data.name}
                </Card.Header>
                <Card.Meta>
                    {data.dataset_id}
                </Card.Meta>
                <Card.Description>
                    <b>{data.type}</b>
                </Card.Description>
                <Card.Meta>
                    Input Length: {data.input_length}
                </Card.Meta>
                <Card.Meta>
                    Total Samples: {data.total_samples}
                </Card.Meta>
            </Card.Content>
            <Card.Content extra>
                <a>
                    <Icon name='user'/>
                    Created by {data.author}
                </a>
                <a style={{float: 'right'}}>
                    {new Date(data.date*1000).toLocaleDateString()}
                </a>
            </Card.Content>
            {!compact ? (
                <Card.Content>
                    <Checkbox label="Select" onClick={() => cardSelected(data.dataset_id)}/>
                </Card.Content>
            ) : ([])}
        </Card>
    );
};

DatasetCard.propTypes = {
    compact: PropTypes.bool,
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
