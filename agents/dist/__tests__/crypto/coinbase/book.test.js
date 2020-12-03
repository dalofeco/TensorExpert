"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
var book_1 = require("../../../crypto/coinbase/book");
var COINBASE_SAMPLE_BOOK_MESSAGES = [
    {
        type: 'received',
        time: '2014-11-07T08:19:27.028459Z',
        product_id: 'BTC-USD',
        sequence: 10,
        order_id: 'd50ec984-77a8-460a-b958-66f114b0de9b',
        size: '1.34',
        price: '502.1',
        side: 'buy',
        order_type: 'limit',
    },
    {
        type: 'received',
        time: '2014-11-09T08:19:27.028459Z',
        product_id: 'BTC-USD',
        sequence: 12,
        order_id: 'dddec984-77a8-460a-b958-66f114b0de9b',
        funds: '3000.234',
        side: 'buy',
        order_type: 'market',
    },
    {
        type: 'open',
        time: '2014-11-07T08:19:27.028459Z',
        product_id: 'BTC-USD',
        sequence: 10,
        order_id: 'd50ec984-77a8-460a-b958-66f114b0de9b',
        price: '200.2',
        remaining_size: '1.00',
        side: 'sell',
    },
    {
        type: 'done',
        time: '2014-11-07T08:19:27.028459Z',
        product_id: 'BTC-USD',
        sequence: 10,
        price: '200.2',
        order_id: 'd50ec984-77a8-460a-b958-66f114b0de9b',
        reason: 'filled',
        side: 'sell',
        remaining_size: '0',
    },
    {
        type: 'match',
        trade_id: 10,
        sequence: 50,
        maker_order_id: 'ac928c66-ca53-498f-9c13-a110027a60e8',
        taker_order_id: '132fb6ae-456b-4654-b4e0-d681ac05cea1',
        time: '2014-11-07T08:19:27.028459Z',
        product_id: 'BTC-USD',
        size: '5.23512',
        price: '400.23',
        side: 'sell',
    },
];
describe('coinbase order books', function () {
    test('get order book from coinbase api', function () {
        return book_1.getOrderBook('BTC-USD').then(function (book) {
            expect(book.sequence).toBeDefined();
            expect(book.asks).toBeDefined();
            expect(book.bids).toBeDefined();
            expect(Array.isArray(book.asks)).toBeTruthy();
            expect(Array.isArray(book.bids)).toBeTruthy();
            expect(book.bids.length).toBeGreaterThan(10);
            expect(book.asks.length).toBeGreaterThan(10);
        });
    });
    test('parse api reference order book messages', function () {
        var valid = 0;
        COINBASE_SAMPLE_BOOK_MESSAGES.forEach(function (rawMsg) {
            var bookMessage = book_1.parseBookMessage(rawMsg);
            if (bookMessage)
                valid += 1;
        });
        expect(valid).toBe(COINBASE_SAMPLE_BOOK_MESSAGES.length);
    });
});
