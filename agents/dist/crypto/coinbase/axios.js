"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
var axios_1 = __importDefault(require("axios"));
var api_1 = require("../../config/api");
// Define custom axios client for coinbase
var CoinbaseAxios = axios_1.default.create({
    baseURL: api_1.CoinbaseApiConfig.baseUri,
});
exports.default = CoinbaseAxios;
