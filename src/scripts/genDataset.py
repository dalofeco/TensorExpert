from Datasets.CryptoDataset import CryptoDataset
import asyncio
import time

asyncio.run(CryptoDataset.generate_dataset({
    'dataset_id': "DaBestID",
    'name': 'Testing 1',
    'time_interval': [time.time() - 3600 * 24, time.time()],
    'time_range': 15,
    'lookahead': 5,
    'step_size': 5,
    'input_variables': ['price', 'volume_24h'],
    'output_variable': 'price',
    'sets': {
        'train': 85,
        'dev': 7.5,
        'test': 7.5
    },
    'exchange': "COINBASE",
    'currency_pair': 'BTC_USD'
}))
