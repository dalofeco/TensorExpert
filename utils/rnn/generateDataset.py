import sqlite3
import pandas as pd
import numpy as np

conn = sqlite3.connect("../databases/CryptoPrices.db");
cursor = conn.cursor();

cursor.execute("SELECT Timestamp, Price FROM BTC");
rows = cursor.fetchall();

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



