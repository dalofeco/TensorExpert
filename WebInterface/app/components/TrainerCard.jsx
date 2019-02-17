import React from 'react'
import PropTypes from "prop-types";
import {Card, Checkbox, Icon, Image} from "semantic-ui-react";

const TrainerCard = ({data, cardClicked, cardSelected}) => {
    return (
        <Card fluid id="TrainerSummaryCard">
            <Image src={'/img/logo.png'}/>
            <Card.Content>
                <Card.Header onClick={() => cardClicked(data.trainer_id)}>
                    {data.name}
                </Card.Header>
                <Card.Meta>
                    {data.dataset_id}
                </Card.Meta>
                <Card.Description>
                    Dataset: {data.dataset_id}
                </Card.Description>
                <Card.Description>
                    Model: {data.model_id}
                </Card.Description>
            </Card.Content>
            <Card.Content extra>
                <a>
                    <Icon name='user'/>
                    Created by {data.author}
                </a>
                <a style={{float: 'right'}}>
                    {data.date}
                </a>
            </Card.Content>
            <Card.Content>
                <Checkbox label="Select" onClick={() => cardSelected(data.trainer_id)}/>
            </Card.Content>
        </Card>
    );
};

TrainerCard.propTypes = {
    cardClicked: PropTypes.func.isRequired,
    cardSelected: PropTypes.func.isRequired,
    data: PropTypes.objectOf(
        PropTypes.shape({
            trainer_id: PropTypes.string,
            name: PropTypes.string,
            author: PropTypes.string,
            dataset_id: PropTypes.string,
            model_id: PropTypes.string,
            description: PropTypes.string,
            date: PropTypes.string,
        })
    ).isRequired,
};

export default TrainerCard;
