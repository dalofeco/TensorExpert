"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.cryptoNdjson = void 0;
/* eslint-disable import/prefer-default-export */
var path_1 = __importDefault(require("path"));
var utils_1 = require("../../utils");
var winston_1 = require("../../config/winston");
var stream_1 = require("./stream");
var env_1 = require("../../config/env");
var logger = winston_1.WinstonModuleLog('data.ndjson');
/**
 * Creates a crypto helper to providing option to add price tick to json via stream
 * @param {string} exchange
 * @param {string} currencyPair
 */
exports.cryptoNdjson = function (exchange) {
    var sessionNow = new Date();
    var sessionDatestring = "" + sessionNow.getFullYear() + sessionNow.getMonth() + sessionNow.getDate() +
        ("" + sessionNow.getHours() + sessionNow.getMinutes());
    var sessionHome = "session-" + sessionDatestring;
    var exchangeHome = path_1.default.join(sessionHome, exchange);
    var tickerHome = path_1.default.join(exchangeHome, 'ticker');
    var orderBookHome = path_1.default.join(exchangeHome, 'book');
    return utils_1.mkdirp(path_1.default.join(env_1.path_config.ndjson_data, sessionHome))
        .then(function () { return utils_1.mkdir(path_1.default.join(env_1.path_config.ndjson_data, exchangeHome)); })
        .then(function () {
        return Promise.all([
            utils_1.mkdir(path_1.default.join(env_1.path_config.ndjson_data, tickerHome)),
            utils_1.mkdir(path_1.default.join(env_1.path_config.ndjson_data, orderBookHome)),
        ]);
    })
        .then(function () { return ({
        name: sessionHome,
        addTickerEntry: function (tick, currencyPair) {
            var now = new Date(tick.time);
            var datestring = "" + now.getFullYear() + now.getMonth() + now.getDate();
            var filename = currencyPair + "-" + datestring + ".ndjson.gz";
            var filepath = path_1.default.join(tickerHome, filename);
            var managedStream = stream_1.getStream(filepath);
            managedStream.stream.write(tick, function (err) {
                if (err)
                    logger.error(err);
            });
        },
        addOrderBookSnapshot: function (orderBook, currencyPair) {
            var now = new Date();
            var datestring = "" + now.getFullYear() + now.getMonth() + now.getDate() + "-" + now.getHours();
            var filename = currencyPair + "-book-" + datestring + ".ndjson.gz";
            var filepath = path_1.default.join(orderBookHome, filename);
            var managedStream = stream_1.getStream(filepath);
            managedStream.stream.write(orderBook, function (err) {
                if (err)
                    logger.error(err);
                else
                    stream_1.closeManagedStream(filename);
            });
        },
        addOrderMessage: function (orderMsg, currencyPair) {
            var now = new Date(orderMsg.time);
            var datestring = "" + now.getFullYear() + now.getMonth() + now.getDate();
            var filename = currencyPair + "-book-orders-" + datestring + ".ndjson.gz";
            var filepath = path_1.default.join(orderBookHome, filename);
            var managedStream = stream_1.getStream(filepath);
            managedStream.stream.write(orderMsg, function (err) {
                if (err)
                    logger.error(err);
            });
        },
        close: stream_1.closeAllStreams,
    }); })
        .catch(function (err) {
        logger.error("Failed to create crypto ndjson helper for " + exchange, { error: err });
        throw new stream_1.NdjsonError("Failed to create crypto ndjson helper for " + exchange);
    });
};
exports.default = exports.cryptoNdjson;
