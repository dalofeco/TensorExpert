import numpy as np
import matplotlib.pyplot as plt

from crypto.book import OrderBook


class OrderBookDataset:

    # Define minimum and maxiumum z scores for dataset
    _min_z = -3
    _max_z = 3

    # Define granularity (in standard deviations)
    _std_granularity = 0.01

    def __init__(self, orderBook: OrderBook):
        self._book = orderBook

    def _book_metrics(self) -> np.array:
        metrics = self._book.metrics()
        return np.array([metrics["time"]])

    def _book_depth_feature(self) -> np.array:

        # Get depth book
        depth_book = self._book.depth_book()

        # Calculations
        sum_of_size = np.sum([depth_book[price] for price in depth_book])  # total size
        price_size = np.array([price * depth_book[price] for price in depth_book])
        n: int = len(price_size)
        avg_price_size = np.sum(price_size) / n
        avg_price = avg_price_size / sum_of_size

        # Variance and std dev
        variance = (
            np.sum([depth_book[price] * price for price in depth_book])
            - (n * avg_price ** 2)
        ) / (n - 1)
        std_dev = np.sqrt(variance)

        # Get min and max price (standard deviations from avg)
        minimum = (self._min_z * std_dev) + avg_price
        maximum = (self._max_z * std_dev) + avg_price

        # Feature array
        depth_feature_zscores = np.arange(
            self._min_z, self._max_z, self._std_granularity
        )

        def get_depth_from_zscore(z_score: float) -> float:
            price = (z_score * std_dev) + avg_price
            return depth_book[price]

        # Get all depths via vectorized function
        get_depths_from_zscores = np.vectorize(get_depth_from_zscore)
        depth_features = get_depths_from_zscores(depth_feature_zscores)

        # Plot both book features' distributions
        plt.subplot(2, 1, 0)
        plt.plot(depth_features)
        plt.show()
        return depth_features
