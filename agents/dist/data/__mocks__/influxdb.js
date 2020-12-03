"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.connectTwitterInflux = exports.connectCryptoInflux = void 0;
exports.connectCryptoInflux = jest.fn().mockResolvedValue(Promise.resolve({
    client: null,
    addEntry: function (_entry, _currencyPair) {
        return Promise.resolve();
    },
}));
exports.connectTwitterInflux = jest.fn().mockResolvedValue(Promise.resolve({
    client: null,
    addEntry: function (_entry, _currencyPair) {
        return Promise.resolve();
    },
}));
