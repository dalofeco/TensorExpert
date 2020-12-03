"use strict";
/* eslint-disable import/prefer-default-export */
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.getCoinbaseProducts = void 0;
var crypto_1 = require("../crypto");
var axios_1 = __importDefault(require("./axios"));
var config_1 = require("./config");
/**
 * Get coinbase products (currency pairs) from API
 * @returns {Promise<string[]>} product id's in local TE format
 */
exports.getCoinbaseProducts = function () {
    return axios_1.default.get(config_1.CoinbaseEndpoints.products)
        .then(function (res) { return res.data; })
        .then(function (products) { return products.map(function (p) { return p.id; }); })
        .then(function (productIds) { return productIds.filter(function (pid) { return Object.values(crypto_1.CurrencyPairs).includes(pid); }); });
};
