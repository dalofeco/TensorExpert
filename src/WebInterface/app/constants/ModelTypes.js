/*

    ModelTypes defines different constant types for dropdown menus

 */

export const LayerTypes = {
    DENSE: {
        text: 'Dense',
        value: 'DENSE',
    },
    DROPOUT: {
        text: 'Dropout',
        value: 'DROPOUT',
        types: {
            REGULAR: {
                text: 'Regular',
                value: 'DROPOUT',
            },
            SPATIAL_1D: {
                text: 'Spatial 1D',
                value: 'SPATIAL_1D',
            },
            SPATIAL_2D: {
                text: 'Spatial 2D',
                value: 'SPATIAL_2D',
            },
            SPATIAL_3D: {
                text: 'Spatial 3D',
                value: 'SPATIAL_3D',
            },
        },
    },
    LSTM: {
        text: 'LSTM',
        value: 'LSTM',
    }

};

export const AlgorithmTypes = {

    RMSPROP: {
        text: "RMSProp",
        value: "RMSPROP"
    },
    ADAM: {
        text: "Adam",
        value: "ADAM",
    },
    GRADIENT_DESCENT: {
        text: "Gradient Descent",
        value: "GRADIENT_DESCENT",
    },
};


export const ActivationTypes = {

    RELU: {
        text: 'ReLU',
        value: 'relu',
    },
    SIGMOID: {
        text: 'Sigmoid',
        value: 'sigmoid',
    },
    HARD_SIGMOID: {
        text: 'Hard Sigmoid',
        value: 'hard_sigmoid'
    },
    SOFTMAX: {
        text: 'Softmax',
        value: 'softmax',
    },
    TANH: {
        text: 'Hyperbolic Tangent',
        value: 'tanh',
    },
};

export const VariableTypes = {

    BYTES: {
        text: 'Bytes',
        value: 'BYTES',
    },
    INTEGER: {
        text: 'Integer',
        value: 'INTEGER',
    },
    DECIMAL: {
        text: 'Decimal',
        value: 'DECIMAL',
    },
};


export const VariableFunctionTypes = {

    INPUT: {
        text: 'Input',
        value: 'INPUT',
    },
    OUTPUT: {
        text: 'Output',
        value: 'OUTPUT',
    }

};
