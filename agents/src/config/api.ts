interface CryptoAPI {
  base_uri: string;
  ws_uri: string;
}

export const CoinbaseAPI: CryptoAPI = {
  base_uri: 'https://api.pro.coinbase.com',
  ws_uri: 'wss://ws-feed.pro.coinbase.com',
};

export const BinanceAPI: CryptoAPI = {
  base_uri: 'https://api.binance.com',
  ws_uri: 'wss://stream.binance.com:9443',
};
