import { Card, Icon, Image } from "semantic-ui-react";
import React from "react";

import '../styles/ModelSummary.scss';

const ModelSummary = ({num}) => {
    return (
        <Card id="ModelSummaryCard">
            <Image src={'/img/logo.png'} />
            <Card.Content>
                <Card.Header>Model {num}</Card.Header>
                <Card.Meta>
                    <span className='date'>Created in 2018</span>
                </Card.Meta>
                <Card.Description>
                    LSTM Model for Deep Learning
                </Card.Description>
            </Card.Content>
            <Card.Content extra>
                <a>
                    <Icon name='user'/>
                    Created by Dalofeco
                </a>
            </Card.Content>
        </Card>
    );
};

export default ModelSummary;
