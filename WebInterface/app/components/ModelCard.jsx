import {Card, Checkbox, Icon, Image} from "semantic-ui-react";
import React from "react";
import PropTypes from "prop-types";

import '../styles/ModelCard.scss';


const ModelCard = ({data, cardClicked, cardSelected}) => {
    return (
        <Card id="ModelSummaryCard">
            <Image src={'/img/logo.png'}/>
            <Card.Content>
                <Card.Header onClick={() => cardClicked(data.model_id)}>{data.model_id}</Card.Header>
                <Card.Meta>
                    <span className='date'>{data.date || 'Not too long ago'}</span>
                </Card.Meta>
                <Card.Description>
                    Input Units: {data.input_units}
                </Card.Description>
                <Card.Description>
                    Output Units: {data.output_units}
                </Card.Description>
            </Card.Content>
            <Card.Content extra>
                <a>
                    <Icon name='user'/>
                    Created by {data.author}
                </a>
            </Card.Content>
            <Card.Content>
                <Checkbox label="Select" onClick={() => cardSelected(data.model_id)}/>
            </Card.Content>
        </Card>
    );
};

ModelCard.propTypes = {
    cardClicked: PropTypes.func.isRequired,
    cardSelected: PropTypes.func.isRequired,
    data: PropTypes.objectOf(
        PropTypes.shape({
            name: PropTypes.string,
            author: PropTypes.string,
            description: PropTypes.string,
            date: PropTypes.string,
            vars: PropTypes.arrayOf(PropTypes.string),
            model_id: PropTypes.string,
            size: PropTypes.string,
        })
    ).isRequired,

};

export default ModelCard;
