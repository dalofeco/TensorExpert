import React, {Component} from 'react';
import {connect} from 'react-redux'
import PropTypes from 'prop-types'
import {
    Container, Divider, Grid,
    Header, Image, List, Segment
} from "semantic-ui-react";
import SimpleNavbar from "../components/SimpleNavbar";

class TrainerContainer extends Component {

    state = {};


    // Run on component mounting
    componentDidMount = () => {
        const { dispatchRefreshTrainers } = this.props;
        dispatchRefreshTrainers();
    };



    //
    // Render trainer content
    //
    render = () => {

        const { trainers } = this.props;

        return (
            <div>
                <SimpleNavbar inverted
                              title="Trainer"
                              mainAction={}
                              altAction={}
                />
                <Container id="MainAppContainer">
                    <TrainerCards trainers={trainers}/>
                </Container>

            </div>
        )

    }
}

// Define property types
TrainerContainer.propTypes = {
    authenticated: PropTypes.bool.isRequired,
    models: ModelsTypes.model,
    loading: PropTypes.bool.isRequired,
    mode: PropTypes.string.isRequired,
    targetID: PropTypes.string,
};

// Maps the ModelsContainer's state to properties
const mapStateToProps = state => {
    return {
        authenticated: state.auth.authenticated,
        models: state.models.models,
        loading: state.models.loading,
        mode: state.models.mode,
        targetID: state.models.targetID,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = {
    dispatchRefreshTrainers: TrainersRefresh,
    dispatchErrorAction: DisplayErrorAction,

};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(TrainerContainer);
