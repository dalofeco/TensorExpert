export const CoinbaseApiConfig = {
  baseUri: 'https://api.pro.coinbase.com',
  wsUri: 'wss://ws-feed.pro.coinbase.com',
};

export const BinanceApiConfig = {
  baseUri: 'https://api.binance.com',
  wsUri: 'wss://stream.binance.com:9443',
};

export const TwitterApiConfig = {
  baseUri: 'https://api.twitter.com',
  bearerToken: process.env.TWITTER_BEARER_TOKEN || '',
  endpoints: {
    stream: '/2/tweets/search/stream',
    rules: '/2/tweets/search/stream/rules',
  },
};

export const HuobiApiConfig = {
  baseUri: '',
  wsUri: '',
  accessKey: process.env.HUOBI_ACCESS_KEY || '',
  secretKey: process.env.HUOBI_SECRET_KEY || '',
};
