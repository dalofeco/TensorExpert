class CryptoTick:
    time: float = 0.0
    price: float = 0.0
    best_bid: float = 0.0
    best_ask: float = 0.0
    volume_24h: float = 0.0


CryptoTickMapping = {
    "time": float,
    "price": float,
    "best_bid": float,
    "best_ask": float,
    "volume_24h": float,
}