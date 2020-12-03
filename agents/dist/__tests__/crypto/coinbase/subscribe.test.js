"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
var subscribe_1 = require("../../../crypto/coinbase/subscribe");
describe('coinbase agent', function () {
    jest.setTimeout(15000);
    test('order book subscription', function () {
        return new Promise(function (resolve) {
            var entries = 0;
            var exit = false;
            var ghettoExit = function () { return undefined; };
            var onBookMessage = jest.fn().mockImplementation(function (bookMsg, currencyPair) {
                if (!exit && entries > 10) {
                    exit = true;
                    return ghettoExit();
                }
                entries += 1;
                expect(currencyPair).toMatch('BTC-USD');
                expect(bookMsg.order_id).toBeDefined();
                expect(bookMsg.price).toBeDefined();
                expect(bookMsg.side).toBeDefined();
                expect(bookMsg.time).toBeDefined();
                expect(bookMsg.type).toBeDefined();
                return undefined;
            });
            var onOrderSnapshot = jest.fn().mockImplementation(function (book, currencyPair) {
                expect(currencyPair).toMatch('BTC-USD');
                expect(book.sequence).toBeDefined();
                expect(book.asks).toBeDefined();
                expect(book.bids).toBeDefined();
                expect(Array.isArray(book.asks)).toBeTruthy();
                expect(Array.isArray(book.bids)).toBeTruthy();
                expect(book.bids.length).toBeGreaterThan(10);
                expect(book.asks.length).toBeGreaterThan(10);
                for (var i = 0; i < 10; i += 1) {
                    var sampleAsk = book.asks[0];
                    expect(sampleAsk.id).toBeDefined();
                    expect(sampleAsk.price).toBeDefined();
                    expect(sampleAsk.size).toBeDefined();
                    expect(typeof sampleAsk.id).toMatch('string');
                    expect(typeof sampleAsk.price).toMatch('number');
                    expect(typeof sampleAsk.size).toMatch('number');
                }
            });
            return subscribe_1.createSubscription(['full'], ['BTC-USD'], { onBookMessage: onBookMessage, onOrderSnapshot: onOrderSnapshot }).then(function (agent) {
                expect(typeof agent.disconnect).toMatch('function');
                ghettoExit = function () {
                    expect(entries).toBeGreaterThan(5);
                    expect(onBookMessage).toBeCalled();
                    expect(onOrderSnapshot).toBeCalled();
                    agent.disconnect().then(resolve);
                };
            });
        });
    });
    test('ticker subscription', function () {
        return new Promise(function (resolve) {
            var entries = 0;
            var exit = false;
            var ghettoExit = function () { return Promise.resolve(); };
            var onTickerEntry = function (tick, currencyPair) {
                if (!exit && entries > 5) {
                    exit = true;
                    return ghettoExit();
                }
                entries += 1;
                expect(currencyPair).toMatch('BTC-USD');
                expect(tick.time).toBeDefined();
                expect(tick.amount).toBeDefined();
                expect(tick.best_ask).toBeDefined();
                expect(tick.best_bid).toBeDefined();
                expect(tick.price).toBeDefined();
                expect(tick.volume_24h).toBeDefined();
                expect(tick.volume_30d).toBeDefined();
                expect(tick.sell_order).toBeDefined();
                return Promise.resolve();
            };
            return subscribe_1.createSubscription(['ticker'], ['BTC-USD'], { onTickerEntry: onTickerEntry }).then(function (agent) {
                expect(typeof agent.disconnect).toMatch('function');
                ghettoExit = function () {
                    expect(entries).toBeGreaterThan(5);
                    return agent.disconnect().then(resolve);
                };
            });
        });
    });
});
