import {Card, Grid, Icon, Image} from "semantic-ui-react";
import React from "react";
import PropTypes from "prop-types";

import '../styles/AgentStatus.scss';

const AgentStatus = ({status}) => {

    let cards = [];
    for (let name in status) {
        if (status.hasOwnProperty(name)) {

            cards.push(
                <Grid.Column id="AgentStatusColumn">
                    <Card id="AgentStatusCard">
                        <Card.Content>
                            <Card.Header id="AgentCardHeader">{name} Agent</Card.Header>
                            <Card.Meta>
                                <span className='date'>{status[name].status}</span>
                            </Card.Meta>
                            <Card.Description>
                                {status[name].active ? "Active" : "Inactive"}
                            </Card.Description>
                        </Card.Content>
                    </Card>
                </Grid.Column>
            )
        }
    }

    return (
        <Grid style={{width: "100%"}}>
            <Grid.Row style={{width: '100%'}}>
                {cards}
            </Grid.Row>
        </Grid>
    )
};

AgentStatus.propTypes = {
    status: PropTypes.objectOf(
        PropTypes.shape({
            status: PropTypes.string.isRequired,
            active: PropTypes.bool.isRequired,
        })
    ).isRequired,

};

export default AgentStatus;
