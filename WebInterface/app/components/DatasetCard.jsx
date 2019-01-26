import { Card, Icon, Image } from "semantic-ui-react";
import React from "react";

import '../styles/DatasetCard.scss';

const DatasetCard = ({num}) => {
    return (
        <Card id="DatasetSummaryCard">
            <Image src={'/img/logo.png'} />
            <Card.Content>
                <Card.Header>Dataset {num}</Card.Header>
                <Card.Meta>
                    <span className='date'>Created in 2018</span>
                </Card.Meta>
                <Card.Description>
                    Crypto Dataset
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

export default DatasetCard;
