import {Card, Checkbox, Divider, Grid, Header, Icon, Image, Item, Segment} from "semantic-ui-react";
import React from "react";
import PropTypes from "prop-types";

import '../styles/ModelCard.scss';
import {ModelsTypes} from "../stores/PropTypes";
import {VariableTypes} from "../constants/ModelTypes";


const ModelCard = ({compact, data, cardClicked, cardSelected}) => {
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
                <Grid style={{margin: '0'}}>
                    <Grid.Row style={{padding: '0.5em'}} columns={2}>

                        <Grid.Column width={8} style={{margin: 0}}>
                            <Header size='tiny' style={{margin: 0}}>Input</Header>
                        </Grid.Column>
                        <Grid.Column width={8} style={{margin: 0}}>
                            <Header size='tiny' style={{margin: 0}}>Output</Header>
                        </Grid.Column>
                    </Grid.Row>
                    <Divider style={{margin: 0}}/>
                    <Grid.Row style={{padding: '0.5em'}} columns={2}>
                        <Grid.Column width={8} style={{margin: 0}}>
                            <Card.Description>
                                {data.variables.map((item, index) => {
                                    if (item.variable_function === 'INPUT')
                                        return (
                                            <Grid divided style={{marginTop: '-0.5rem'}}>
                                                <Grid.Row style={{padding: 0}}>
                                                    <Grid.Column width={8} style={{margin: 0}}>
                                                        <b style={{float: 'right'}}>{item.variable_name}</b>
                                                    </Grid.Column>
                                                    <Grid.Column width={8}  style={{margin: 0}}>
                                                        <i style={{float: 'left'}}>{VariableTypes[item.variable_type].text.toLowerCase()}</i>
                                                    </Grid.Column>
                                                </Grid.Row>
                                            </Grid>
                                        )
                                })}
                            </Card.Description>
                        </Grid.Column>
                        <Grid.Column width={8} style={{margin: 0}}>
                            <Card.Description>
                                {data.variables.map((item, index) => {
                                    if (item.variable_function === 'OUTPUT')
                                        return (
                                            <Grid divided style={{marginTop: '-0.5rem'}}>
                                                <Grid.Row style={{padding: 0}}>
                                                    <Grid.Column width={8} style={{margin: 0}}>
                                                        <b style={{float: 'right'}}>{item.variable_name}</b>
                                                    </Grid.Column>
                                                    <Grid.Column width={8}  style={{margin: 0}}>
                                                        <i style={{float: 'left'}}>{VariableTypes[item.variable_type].text.toLowerCase()}</i>
                                                    </Grid.Column>
                                                </Grid.Row>
                                            </Grid>
                                        )
                                })}
                            </Card.Description>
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
                    {new Date(data.date * 1000).toLocaleDateString()}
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
