"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.HuobiApiConfig = exports.TwitterApiConfig = exports.BinanceApiConfig = exports.CoinbaseApiConfig = void 0;
exports.CoinbaseApiConfig = {
    baseUri: 'https://api.pro.coinbase.com',
    wsUri: 'wss://ws-feed.pro.coinbase.com',
};
exports.BinanceApiConfig = {
    baseUri: 'https://api.binance.com',
    wsUri: 'wss://stream.binance.com:9443',
};
exports.TwitterApiConfig = {
    baseUri: 'https://api.twitter.com',
    endpoints: {
        sample: {
            bearerToken: process.env.TWITTER_SAMPLE_BEARER_TOKEN || '',
            stream: '/2/tweets/sample/stream',
        },
        filter: {
            bearerToken: process.env.TWITTER_FILTER_BEARER_TOKEN || '',
            stream: '/2/tweets/search/stream',
            rules: '/2/tweets/search/stream/rules',
        },
    },
};
exports.HuobiApiConfig = {
    baseUri: '',
    wsUri: '',
    accessKey: process.env.HUOBI_ACCESS_KEY || '',
    secretKey: process.env.HUOBI_SECRET_KEY || '',
};
