"use strict";
var __assign = (this && this.__assign) || function () {
    __assign = Object.assign || function(t) {
        for (var s, i = 1, n = arguments.length; i < n; i++) {
            s = arguments[i];
            for (var p in s) if (Object.prototype.hasOwnProperty.call(s, p))
                t[p] = s[p];
        }
        return t;
    };
    return __assign.apply(this, arguments);
};
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.parseBookMessage = exports.CoinbaseBookMessageOrderTypes = exports.CoinbaseBookMessageTypes = exports.getOrderBook = exports.a = void 0;
var error_1 = require("../../api/error");
// import { WinstonModuleLog } from '../../config/winston';
var error_2 = require("../../error");
var axios_1 = __importDefault(require("./axios"));
var config_1 = require("./config");
exports.a = 1;
// const logger = WinstonModuleLog('crypto.coinbase.book');
// const orderBooks: OrderBooks = {};
/**
 * Get a snapshot from Coinbase API of order book
 * @param {string} currencyPair  currency pair to get snapshot for
 * @returns {OrderBook}
 */
exports.getOrderBook = function (currencyPair) {
    // Define order book level
    // Order book levels are
    //   1	- Only the best bid and ask
    //   2	- Top 50 bids and asks (aggregated)
    //   3	- Full order book (non aggregated)
    var level = 3;
    // Request from Coinbase API order book endpoint
    return axios_1.default.get(config_1.CoinbaseEndpoints.orderBook(currencyPair), { params: { level: level } })
        .then(function (res) { return res.data; })
        .then(function (book) {
        // Semi-validate book object
        if (!book.bids || !book.asks || !book.sequence)
            throw new error_1.ApiError("Failed to get valid order book snapshot: " + JSON.stringify(book, null, 2));
        // Process asks
        var asks = book.asks.map(function (ask) { return ({
            price: parseFloat(ask[0]),
            size: parseFloat(ask[1]),
            id: ask[2],
        }); });
        // Process bids
        var bids = book.bids.map(function (bid) { return ({
            price: parseFloat(bid[0]),
            size: parseFloat(bid[1]),
            id: bid[2],
        }); });
        // Get sequence number
        var sequence = parseInt(book.sequence, 10);
        return {
            sequence: sequence,
            bids: bids,
            asks: asks,
        };
    });
};
// Define constants for message types
exports.CoinbaseBookMessageTypes = {
    received: 'received',
    open: 'open',
    done: 'done',
    match: 'match',
    change: 'change',
    stop: 'stop',
};
// Define constants for order types
exports.CoinbaseBookMessageOrderTypes = {
    limit: 'limit',
    market: 'market',
};
/**
 * Validates an incoming order message
 * @param {any} orderMsg
 * @returns {CoinbaseBookMessage}
 * @throws {DataError}
 */
exports.parseBookMessage = function (msg) {
    // const mandatoryOrderFields = ['type', 'time', 'product_id', 'sequence', 'order_id', 'size', 'price', 'order_type'];
    // if (!mandatoryOrderFields.every((key) => Object.keys(msg).includes(key)))
    //   throw new DataError(`Missing mandatory fields from order message! Got :${Object.keys(msg)}`);
    var currencyPair = msg.product_id;
    // Parse generic entries
    var genericBookMessage = {
        type: "" + msg.type,
        sequence: parseInt(msg.sequence, 10),
        time: Date.parse(msg.time),
        price: parseFloat(msg.price),
        order_id: "" + msg.order_id,
        side: msg.side === 'sell' ? 'sell' : 'buy',
    };
    // More specifically parse book message
    var bookMessage = (function () {
        switch (msg.type) {
            case exports.CoinbaseBookMessageTypes.received:
                return __assign(__assign({}, genericBookMessage), { size: parseFloat(msg.size), order_type: "" + msg.order_type });
            case exports.CoinbaseBookMessageTypes.open:
                return __assign(__assign({}, genericBookMessage), { remaining_size: parseFloat(msg.remaining_size) });
            case exports.CoinbaseBookMessageTypes.done:
                return __assign(__assign({}, genericBookMessage), { reason: "" + msg.reason, remaining_size: parseFloat(msg.remaining_size) });
            case exports.CoinbaseBookMessageTypes.match:
                return __assign(__assign({}, genericBookMessage), { maker_order_id: "" + msg.maker_order_id, taker_order_id: "" + msg.taker_order_id, size: parseFloat(msg.size) });
            case exports.CoinbaseBookMessageTypes.change:
                return __assign(__assign({}, genericBookMessage), { new_size: msg.new_size !== undefined ? parseFloat(msg.new_size) : undefined, old_size: msg.new_size !== undefined ? parseFloat(msg.old_size) : undefined, new_funds: msg.new_size !== undefined ? parseFloat(msg.new_funds) : undefined, old_funds: msg.new_size !== undefined ? parseFloat(msg.old_funds) : undefined });
            case exports.CoinbaseBookMessageTypes.stop:
                return __assign({}, genericBookMessage);
            default:
                throw new error_2.DataError("Unrecognized book message type: " + msg.type);
        }
    })();
    return [bookMessage, currencyPair];
};
