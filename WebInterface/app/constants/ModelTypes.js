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

};

export const ActivationTypes = {

    RELU: {
        text: 'ReLU',
        value: 'RELU',
    },
    SIGMOID: {
        text: 'Sigmoid',
        value: 'SIGMOID',
    },
    SOFTMAX: {
        text: 'Softmax',
        value: 'SOFTMAX',
    },
    TANH: {
        text: 'Hyperbolic Tangent',
        value: 'TANH',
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
