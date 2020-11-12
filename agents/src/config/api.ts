interface API {
  base_uri: string;
}

interface CryptoAPI extends API {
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

export const TwitterAPI = {
  base_uri: 'https://api.twitter.com',
  bearer_token: process.env.TWITTER_BEARER_TOKEN || '',
  endpoints: {
    stream: '/2/tweets/search/stream',
    rules: '/2/tweets/search/stream/rules',
  },
};
