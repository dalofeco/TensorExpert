import numpy as np


# Converts orders to numpy arrays
def convert_order_to_numpy(order: dict) -> np.array:
    return np.array(
        [
            order["price"],
            order["size"],
            order["id"],
        ]
    )


# Converts to dict from numpy array
def convert_order_from_numpy(order: dict) -> dict:
    return {
        "price": order["price"],
        "size": order["size"],
        "id": order["id"],
    }
