import React from 'react'
import PropTypes from "prop-types";
import {Card, Checkbox, Grid, Header, Icon, Image} from "semantic-ui-react";
import {TrainerTypes} from "../constants/TrainerTypes";

const TrainerCard = ({data, cardClicked, cardSelected}) => {
    return (
        <Card fluid id="TrainerSummaryCard">
            <Image src={'/img/logo.png'}/>
            <Card.Content style={{textAlign: 'center'}}>
                <Card.Header onClick={() => cardClicked(data.trainer_id)}>
                    {data.name}
                </Card.Header>
                <Card.Meta>
                    {TrainerTypes[data.type].text}
                </Card.Meta>
                <Grid style={{marginTop: '-0.5rem'}}>
                    <Grid.Row>
                        <Grid.Column width={8} style={{textAlign: 'left'}}>
                            <Card.Meta>
                                <Header size='tiny'>Dataset ID</Header>
                                {data.dataset_id}
                            </Card.Meta>
                        </Grid.Column>
                        <Grid.Column width={8} style={{textAlign: 'right'}}>
                            <Card.Meta>
                                <Header size='tiny'>Model ID</Header>
                                {data.model_id}
                            </Card.Meta>
                        </Grid.Column>
                    </Grid.Row>
                </Grid>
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
