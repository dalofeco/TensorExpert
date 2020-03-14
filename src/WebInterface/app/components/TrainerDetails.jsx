import React, {Component} from 'react';
import {
    Button,
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";

import PropTypes from "prop-types";


class TrainerDetails extends Component {


    render = () => {

        const { trainer } = this.props;

        return (
            <Segment>
                <Header>
                    {trainer.name}
                </Header>
                {trainer.trainer_id}
                <Segment basic>
                    Dataset ID: {trainer.dataset_id}
                </Segment>
                <Segment>
                    Model ID: {trainer.model_id}
                </Segment>
            </Segment>
        )
    }
}


TrainerDetails.propTypes = {
    trainer: PropTypes.object.isRequired,
};

export default TrainerDetails;
