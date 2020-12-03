"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
var products_1 = require("../../../crypto/coinbase/products");
var crypto_1 = require("../../../crypto/crypto");
describe('coinbase products api', function () {
    test('fetch and cross-reference available products', function () {
        return products_1.getCoinbaseProducts().then(function (products) {
            expect(products).toBeTruthy();
            expect(products.length).toBeGreaterThan(5);
            var supportedProducts = Object.values(crypto_1.CurrencyPairs);
            products.forEach(function (product) {
                expect(supportedProducts.includes(product)).toBeTruthy();
            });
        });
    });
});
