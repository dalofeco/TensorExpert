from data.ndjson.crypto.book import get_book_order_stream
from data.ndjson.crypto.book import get_book_snapshot
from crypto.order import convert_order_to_numpy

from sortedcontainers import SortedDict
import numpy as np

import logging

from typing import List
from typing import Union


class OrderBook:

    # Define floating point precision for price
    _PRICE_PRECISION = 8

    # Define indices for order numpy
    _PRICE_IDX = 0
    _SIZE_IDX = 1
    _ID_IDX = 2

    def __init__(self, session_name: str, exchange: str, currency_pair: str):

        # Define module logger
        self.logger = logging.getLogger(f"{__name__}.{exchange}.{currency_pair}")

        # Order book details
        self.session_name = session_name
        self.exchange = exchange
        self.currency_pair = currency_pair

        # Define order book
        self._bids = SortedDict()
        self._asks = SortedDict()

        # Order book metadata
        self._sequence: int = 0
        self._time: int = 0

        # Metrics
        self._ticker: float = 0
        self._spread: float = 0
        self._volume: float = 0

        self._maximum: float = 0
        self._minimum: float = float("inf")

        # Read order book snapshot from file
        order_book_snapshot = get_book_snapshot(session_name, exchange, currency_pair)

        # Ingest snapshot bids
        for bid in order_book_snapshot["bids"]:
            self._add_order({**bid, "side": "buy"})

        # Ingest snapshot asks
        for ask in order_book_snapshot["asks"]:
            self._add_order({**ask, "side": "sell"})

        # Get stream for incoming new orders
        self.order_stream = get_book_order_stream(session_name, exchange, currency_pair)

    def metrics(self):
        return {
            "time": self._time,
            "sequence": self._sequence,
            "ticker": self._ticker,
            "spread": self._spread,
            "mid_price": (self.get_best_ask() - self.get_best_bid()) / 2,
        }

    def depth_book(self) -> SortedDict:
        """Get an order depth book (level 2)"""

        depth_book = SortedDict()

        # Get all price points for bids
        for price in self._bids:
            depth_book[price] = self.get_bids_depth(price)

        # Get all price points for asks
        for price in self._asks:
            depth_book[price] = self.get_asks_depth(price)

        return depth_book

    def level2_snapshot(self) -> dict:
        """Get a level 2 snapshot"""

        bids_depth = SortedDict()
        for price in self._bids:
            bids_depth[price] = self.get_bids_depth(price)

        # Calculate depth of
        asks_depth = SortedDict()
        for price in self._asks:
            asks_depth[price] = self.get_asks_depth(price)

        return {
            **self.metrics(),
            "bids": bids_depth,
            "asks": asks_depth,
        }

    def level3_snapshot(self) -> dict:
        """Get a raw level 3 snapshot"""
        return {
            **self.metrics(),
            "bids": [self._bids[price] for price in self._bids],
            "asks": [self._asks[price] for price in self._asks],
        }

    def _round_price(self, price: float) -> float:
        return round(price, self._PRICE_PRECISION)

    def _add_order(self, order: dict):
        """Add an order to the order book"""

        # Get the rounded price and side boolean
        price = self._round_price(order["price"])
        buy: bool = order["side"] == "buy"

        # Get asks or bids depending on side
        orders = self.get_asks(price) if buy else self.get_bids(price)

        # Convert to numpy array
        np_order = convert_order_to_numpy(order)
        if orders is None:
            orders = np.array([np_order])
        else:
            orders.append(np_order)

        # Update bids or asks depending on side
        if buy:
            self._bids[price] = orders
        else:
            self._asks[price] = orders

    def get_best_bid(self) -> float:
        return self._bids.peekitem(-1)[self._PRICE_IDX]

    def get_best_ask(self) -> float:
        return self._asks.peekitem(0)[self._PRICE_IDX]

    def get_bids(self, price: float) -> np.array:
        """Get bids from order book for specific price"""
        round_price = self._round_price(price)
        return self._bids.get(round_price)

    def get_bids_depth(self, price: float) -> float:
        round_price = self._round_price(price)
        bids = self.get_bids(round_price)
        return sum([bid[self._SIZE_IDX] for bid in bids])

    def get_asks(self, price: float) -> np.array:
        """Get asks from order book for specific price"""
        round_price = self._round_price(price)
        return self._asks.get(round_price)

    def get_asks_depth(self, price: float) -> float:
        round_price = self._round_price(price)
        asks = self.get_asks(round_price)
        return sum([ask[self._SIZE_IDX] for ask in asks])

    def get_orders(self, price: float) -> float:
        round_price = self._round_price(price)
        if round_price >= self.get_best_ask():
            return self.get_asks(round_price)
        if round_price <= self.get_best_bid():
            return self.get_bids(round_price)

    def _remove_order(self, order: dict):
        """Remove bid order from order book"""
        price = self._round_price(order["price"])
        orders: Union[np.array, None] = None
        buy: bool = order["side"] == "buy"

        if buy:
            orders = self.get_asks(price)
        else:
            orders = self.get_bids(price)

        if orders is None:
            self.logger.warn(
                "Not removing bid at price {price} without entries in book"
            )

        # Remove order from orders sorted dict
        else:
            # Remove bids with matching id
            orders = [o for o in orders if o[self._ID_IDX] != order[self._ID_IDX]]
            if len(orders) > 0:
                if buy:
                    self._bids[price] = orders
                else:
                    self._asks[price] = orders
            else:
                if buy:
                    del self._bids[price]
                else:
                    del self._asks[price]

    def _process_order(self, order: dict):
        """Process new order into order book"""

        # Assert proper sequence order
        if self._sequence >= order["sequence"]:
            self.logger.warning(
                f"Got bad sequenced order: {self._sequence} vs {order['sequence']}"
            )
            return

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

        # Update last sequence and time
        self._sequence = order["sequence"]
        self._time = order["time"]

    def _process_recieved_order(self, order: dict):
        """Process a receieved order"""
        # Get order details
        self._add_order(order)

    def _process_open_order(self, order: dict):
        """Process an opened order"""
        self._add_order(order)

    def _process_done_order(self, order: dict):
        self._remove_order(order)

    def _process_match_order(self, order: dict):
        """Process a match order"""

        # Get order details
        price = self._round_price(order["price"])
        size = order["size"]
        orders: Union[np.array, None] = None
        buy: bool = order["side"] == "buy"

        # Get orders from book depending on side
        orders = self.get_bids(price) if buy else self.get_asks(price)

        # Can't match if there are no orders
        if orders is None:
            self.logger.warning("Can't match at price {price} without order book bids!")
            return

        # Matching id must be first order
        if orders[0][self._ID_IDX] != order["maker_order_id"]:
            self.logger.warning("Maker order id does not match first order!")
            return

        # Remove order if fully matched
        if orders[0][self._SIZE_IDX] == size:
            if buy:
                self._bids[price] = orders[1:]
            else:
                self._asks[price] = orders[1:]

        # Update size if partial match
        else:
            orders[0][self._SIZE_IDX] -= size
            if buy:
                self._bids[price] = orders
            else:
                self._asks[price] = orders

        self._ticker = order["price"]

    def _process_change_order(self, order: dict):
        """Process a change order"""

        # Get order details
        price = self._round_price(order["price"])
        orders: Union[np.array, None] = None
        buy: bool = order["side"] == "buy"

        # Get orders from book depending on side
        orders = self.get_bids(price) if buy else self.get_asks(price)

        # Make sure order specific in order book
        if not orders or not any(o[self._ID_IDX] == order["id"] for o in orders):
            self.logger.warning("Could not find order to change!")
            return

        index = [o[self._ID_IDX] for o in orders].index(order["id"])
        orders[index][self._SIZE_IDX] = order["new_size"]

        if buy:
            self._bids[price] = orders
        else:
            self._asks[price] = orders

    def _process_activate_order(self, order: dict):
        self.logger.warning("What the fuck is an activate order?!")
