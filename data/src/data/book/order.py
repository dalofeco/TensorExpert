import numpy as np


# Converts orders to numpy arrays
def convert_order_to_numpy(order: dict):
    return np.array(
        [
            order["price"],
            order["size"],
            order["id"],
        ]
    )
