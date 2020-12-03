"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
var ticker_1 = require("../../../crypto/coinbase/ticker");
var COINBASE_REFERENCE_TICKER_MESSAGES = [
    {
        type: 'ticker',
        trade_id: 20153558,
        sequence: 3262786978,
        time: '2017-09-02T17:05:49.250000Z',
        product_id: 'BTC-USD',
        price: '4388.01000000',
        side: 'buy',
        last_size: '0.03000000',
        best_bid: '4388',
        best_ask: '4388.01',
        open_24h: '4355.23',
        low_24h: '4355.23',
        high_24h: '4355.23',
        volume_24h: '22345.23',
        volume_30d: '23343435.32',
    },
];
describe('coinbase ticker', function () {
    test('parse reference coinbase api ticker messages', function () {
        var valid = 0;
        COINBASE_REFERENCE_TICKER_MESSAGES.forEach(function (rawMsg) {
            var tickerMessage = ticker_1.parseTickerMessage(rawMsg);
            if (tickerMessage)
                valid += 1;
        });
        expect(valid).toBe(COINBASE_REFERENCE_TICKER_MESSAGES.length);
    });
});
