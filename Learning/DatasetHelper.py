'''
DatasetHelper.py by Dalofeco

The DatasetHelper class connects to the MongoDB and reshapes 
the data to be usable in the training process.

March 2018
'''

import pandas as pd
import numpy as np
from Databases.MongoHelper import MongoHelper

class DatasetHelper():

    def __init__(self, exchanges, currencyPair):
        
        # Define mongo helpers assoc array
        self.mongoHelpers = {}
        
        # For each exchange
        for exchange in exchanges:
            
            # Set mongo helper for each currency 
            self.mongoHelpers[exchange] = MongoHelper(exchange, currencyPair)
    
    
    datasets = [ {'prices': [], 'futurePrices': [] } ];
    datasetIndex = 0;


    # For every but the last
    for i in range(0, len(rows)-1):

        # If next entry's timestamp is not within 15 seconds
        if (rows[i+1][0] - rows[i][0] > 15):
            # Divide the dataset
            datasetIndex += 1;
            datasets.append({'prices': [], 'futurePrices': []});

        datasets[datasetIndex]['prices'].append(rows[i][1]);
        datasets[datasetIndex]['futurePrices'].append(rows[i+1][1]);

    index = 0;
    for d in datasets:
        if len(d['prices']) > 20:
            dataset = {'price': d['prices'], 
                        'futurePrice': d['futurePrices']};

            df = pd.DataFrame(data=dataset, dtype=np.float64);
            df.to_csv("datasets/prices" + str(index) + ".csv");
            print("Exported dataset #" + str(index) + " successfuly!");
        else:
            print("Dataset number " + str(index) + " is too short.");

        index += 1;

    print("DONE!");



