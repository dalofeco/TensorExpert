import React, { Component } from "react";
import PropTypes from "prop-types";
import { Button, Icon, Message, Modal } from "semantic-ui-react";
import {Link} from "react-router-dom";
import {connect} from "react-redux";
import {
    ClearErrorAction,
} from "../actions/UIActions";

/*
 * Define simple function based LoginForm component
 */
class ErrorModal extends Component {


    // Green action click handler
    clickGreenAction = () => {

        const { error, dispatchClearError } = this.props;
        if (error.greenAction) error.greenAction();
        dispatchClearError();
    };

    // Red action click handler
    clickRedAction = () => {

        const { error, dispatchClearError } = this.props;
        if (error.redAction) error.redAction();
        dispatchClearError();
    };

    // Close the error without any action
    closeError = () => {
        const {dispatchClearError} = this.props;
        dispatchClearError();
    };

    //
    // Render function for component
    render = () => {

        // Extract open state of modal
        const { error } = this.props;

        return (
            <Modal open={error.occurred} onClose={this.closeError} basic>
                <Modal.Header>
                    Oops.. an error has occurred!
                </Modal.Header>

                <Modal.Content>
                        {error.message}
                </Modal.Content>

                <Modal.Actions>

                    {error.redLabel ? (
                        <Button basic color='red' onClick={this.clickGreenAction} inverted>
                            <Icon name='remove'/> {error.redLabel || "No"}
                        </Button>
                    ) : null}

                    {error.greenLabel ? (
                        <Button color='green' onClick={this.clickGreenAction} inverted>
                            <Icon name='checkmark'/> {error.greenLabel || "Yes"}
                        </Button>
                    ) : null}

                </Modal.Actions>

            </Modal>
        );
    };
}

// Define properties that MUST be passed in
ErrorModal.propTypes = {
    error: PropTypes.objectOf(PropTypes.shape({
        occurred: PropTypes.bool.isRequired,
        message: PropTypes.string.isRequired,
        greenAction: PropTypes.func,
        greenLabel: PropTypes.string,
        redAction: PropTypes.func,
        redLabel: PropTypes.string,
    })).isRequired,
};


// Maps the state to properties
const mapStateToProps = state => {
    return {
        error: state.ui.error,
    }
};

// Maps the dispatcher wrapper methods to properties
const mapDispatchToProps = dispatch => {
    return {
        dispatchClearError: () => dispatch(ClearErrorAction()),
    }
};

export default connect(
    mapStateToProps,
    mapDispatchToProps
)(ErrorModal);
