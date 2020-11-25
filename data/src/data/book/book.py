from ndjson.crypto.book import get_book_order_stream
from ndjson.crypto.book import get_book_snapshot
from book.order import convert_order_to_numpy

import numpy as np
import logging


class OrderBook:

    # Order book details
    session_name: str = ""
    exchange: str = ""
    currency_pair: str = ""

    # Define order book
    bids = np.array()
    asks = np.array()
    sequence: int = 0
    time: int = 0

    def __init__(self, session_name: str, exchange: str, currency_pair: str):

        # Define module logger
        self.logger = logging.getLogger(f"{__name__}.{exchange}.{currency_pair}")

        # Save constructor params
        self.session_name = session_name
        self.exchange = exchange
        self.currency_pair = currency_pair

        # Read order book snapshot from file
        order_book_snapshot = get_book_snapshot(session_name, exchange, currency_pair)

        # Get bids and asks in np array format
        self.bids = np.array(map(convert_order_to_numpy, order_book_snapshot["bids"]))
        self.asks = np.array(map(convert_order_to_numpy, order_book_snapshot["asks"]))
        self.sequence = ""
        self.order_stream = get_book_order_stream(session_name, exchange, currency_pair)

    def process_order(self, order: dict):

        # Assert proper sequence order
        if self.sequence >= order["sequence"]:
            self.logger.warning(
                f"Got bad sequenced order: {self.sequence} vs {order['sequence']}"
            )
            return

        # Update sequence
        self.sequence = order["sequence"]

        # Handle order of types
        order_type = order["type"]
        if order_type == "recieved":
            self._process_recieved_order(order)

        elif order_type == "open":
            self._process_open_order(order)

        elif order_type == "done":
            self._process_done_order(order)

        elif order_type == "match":
            self._process_match_order(order)

        elif order_type == "change":
            self._process_change_order(order)

        elif order_type == "activate":
            self._process_activate_order(order)

        else:
            raise Exception(f"Unrecognized order type: {order_type}")

        self.sequence = order["sequence"]
        self.time = order["time"]

    def _process_recieved_order(self, order_dict: dict):
        """Process a receieved order"""
        # Get order details
        order = convert_order_to_numpy(order_dict)
        if order_dict["side"] == "buy":
            self.bids.append(order)
        elif order_dict["side"] == "sell":
            self.asks.append(order)

    def _process_open_order(self, order: dict):
        pass

    def _process_done_order(self, order: dict):
        pass

    def _process_match_order(self, order: dict):
        pass

    def _process_change_order(self, order: dict):
        pass

    def _process_activate_order(self, order: dict):
        pass
