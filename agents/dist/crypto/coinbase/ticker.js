"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.parseTickerMessage = exports.a = void 0;
var error_1 = require("../../error");
exports.a = 1;
/**
 * Parse an incoming raw ticker message
 * @param {any} msg  raw message from api
 * @returns {[CoinbasePriceTickEntry, string]}  parsed tick entry and currency pair
 * @throws {DataError}
 */
exports.parseTickerMessage = function (msg) {
    if (!msg)
        throw new error_1.DataError('No ticker message provided');
    if (msg.type !== 'ticker')
        throw new error_1.DataError("Can't parse a non-ticker message: " + msg.type);
    // Define mandatory fields
    var mandatoryTickerFields = [
        'price',
        'volume_24h',
        'volume_30d',
        'open_24h',
        'low_24h',
        'high_24h',
        'product_id',
        'best_bid',
        'best_ask',
    ];
    // Validate mandatory fields are included
    mandatoryTickerFields
        .map(function (key) { return [Object.keys(msg).includes(key), key]; })
        .forEach(function (_a) {
        var valid = _a[0], key = _a[1];
        if (!valid)
            throw new error_1.DataError("Mandatory price tick field " + key + " is not provided");
    });
    // Get the currency pair
    var currencyPair = msg.product_id;
    // Create db entry
    var tickerEntry = {
        time: Date.parse(msg.time),
        price: parseFloat("" + msg.price),
        amount: parseFloat("" + msg.last_size),
        best_ask: parseFloat("" + msg.best_ask),
        best_bid: parseFloat("" + msg.best_bid),
        volume_24h: parseFloat("" + msg.volume_24h),
        volume_30d: parseFloat("" + msg.volume_30d),
        sell_order: ("" + msg.side).toLowerCase() !== 'buy',
    };
    return [tickerEntry, currencyPair];
};
