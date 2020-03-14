import PropTypes from 'prop-types';

export const AgentsTypes = {

};


export const AuthTypes = {

};


export const DatasetsTypes = {

};


export const ModelsTypes = {
    model: PropTypes.objectOf(
        PropTypes.shape({
            name: PropTypes.string,
            author: PropTypes.string,
            description: PropTypes.string,
            date: PropTypes.string,
            variables: PropTypes.arrayOf(PropTypes.string),
            modelID: PropTypes.string,
            dense_multiplier: PropTypes.number,
            input_units: PropTypes.number,
            activation_type: PropTypes.string,
        })
    ).isRequired,
};


export const UITypes = {


};
