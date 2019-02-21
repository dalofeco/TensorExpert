import abc


# Define base model type
class ModelType(abc.ABC):

    # Map [] notation to attributes
    @staticmethod
    def __getitem__(self, item):
        return getattr(self, item)


#
# Define optimizer algorithms
#
class OptimizerAlgorithms(ModelType):

    # Define algorithms
    ADAM = 'ADAM'
    RMS_PROP = 'RMS_PROP'
    GRADIENT_DESCENT = 'GRADIENT_DESCENT'

    # Define all into one list
    list = [ADAM, RMS_PROP, GRADIENT_DESCENT]


#
# Define layer types
#
class LayerTypes(ModelType):

    # Define types
    DENSE = 'DENSE'
    DROPOUT = 'DROPOUT'
    LSTM = 'LSTM'

    # Define all into one list
    list = [DENSE, DROPOUT, LSTM]

    # Inner layer types distinction
    class DropoutLayerTypes:
        DROPOUT = 'DROPOUT'
        SPATIAL_DROPOUT_1D = 'SPATIAL_DROPOUT_1D'
        SPATIAL_DROPOUT_2D = 'SPATIAL_DROPOUT_2D'
        SPATIAL_DROPOUT_3D = 'SPATIAL_DROPOUT_3D'
        list = [DROPOUT, SPATIAL_DROPOUT_1D, SPATIAL_DROPOUT_2D, SPATIAL_DROPOUT_3D]


#
# Define activation function types
#
class ActivationTypes(ModelType):

    # Define types
    RELU = 'relu'
    SIGMOID = 'sigmoid'
    SOFTMAX = 'softmax'
    TANH = 'tanh'
    HARD_SIGMOID = 'hard_sigmoid'

    # Define all into one list
    list = [RELU, SIGMOID, SOFTMAX, TANH, HARD_SIGMOID]
