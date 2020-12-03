"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.CoinbaseEndpoints = void 0;
/* eslint-disable import/prefer-default-export */
exports.CoinbaseEndpoints = {
    products: '/products',
    orderBook: function (pid) { return "/products/" + pid + "/book"; },
    channels: {
        ticker: 'ticker',
        full: 'full',
    },
};
