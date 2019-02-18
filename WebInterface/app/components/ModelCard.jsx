import {Card, Checkbox, Grid, Icon, Image, Item} from "semantic-ui-react";
import React from "react";
import PropTypes from "prop-types";

import '../styles/ModelCard.scss';


const ModelCard = ({compact, data, cardClicked, cardSelected}) => {

    console.log(data.variables)

    return (

        <Card id="ModelSummaryCard">
            {!compact ? (
                <Image src={'/img/logo.png'}/>
            ) : ([])
            }
            <Card.Content style={{textAlign: 'center'}}>
                <Card.Header onClick={() => cardClicked(data.model_id)}>
                    {data.model_id}
                </Card.Header>
                <Card.Meta>
                    Input Units: {data.input_units}
                </Card.Meta>
                <Card.Meta>
                    Output Units: {data.output_units}
                </Card.Meta>
                <Card.Description>
                    {data.variables.map((item, index) => (
                        <Grid style={{marginTop: '-0.5rem'}}>
                            <Grid.Row style={{padding: '0.5em'}}>
                                <Grid.Column width={6} style={{textAlign: 'right'}}>
                                    <b>{item.variable_function}</b>
                                </Grid.Column>
                                <Grid.Column width={4} style={{textAlign: 'center'}}>
                                    <i>{item.variable_name}</i>
                                </Grid.Column>
                                <Grid.Column width={6} style={{textAlign: 'left'}}>
                                    <i>{item.variable_type}</i>
                                </Grid.Column>
                            </Grid.Row>
                        </Grid>
                    ))}
                </Card.Description>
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
                    <Checkbox label="Select" onClick={() => cardSelected(data.model_id)}/>
                </Card.Content>
            ) : ([])}
        </Card>
    );
};

ModelCard.propTypes = {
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
            model_id: PropTypes.string,
            size: PropTypes.string,
        })
    ).isRequired,

};

export default ModelCard;
