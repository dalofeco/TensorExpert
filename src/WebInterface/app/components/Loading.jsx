import React from "react";
import PropTypes from "prop-types";
import { Modal, Loader } from "semantic-ui-react";

/*
 * Define simple function based LoginForm component
 */
const Loading = ({loading}) => {
    return (
        <Modal open={loading} basic>
                        <Loader size='massive'>
                        Loading
                        </Loader>
        </Modal>
    );
};

// Define properties that MUST be passed in
Loading.propTypes = {
    loading: PropTypes.bool.isRequired,
};

export default Loading;
