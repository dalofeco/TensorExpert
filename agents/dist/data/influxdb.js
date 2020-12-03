"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.connectTwitterInflux = exports.connectCryptoInflux = void 0;
var flat_1 = __importDefault(require("flat"));
var influx_1 = require("influx");
var influx_2 = require("../config/influx");
var connectInternal = function (dbName) {
    var client = new influx_1.InfluxDB({
        host: influx_2.influxHost,
        port: influx_2.influxPort,
        database: dbName,
    });
    return client
        .getDatabaseNames()
        .then(function (names) { return (!names.includes(dbName) ? client.createDatabase(dbName) : Promise.resolve()); })
        .then(function () { return client; });
};
exports.connectCryptoInflux = function (db) {
    return connectInternal(db).then(function (client) { return ({
        client: client,
        addEntry: function (entry, currencyPair) {
            // Define relevant info to add to data point
            var entry_values = {
                price: entry.price,
                best_bid: entry.best_bid,
                best_ask: entry.best_ask,
                volume_24h: entry.volume_24h,
            };
            // Define list of points to add
            var points = [
                {
                    measurement: 'ticker',
                    tags: { currency_pair: currencyPair.replace('-', '_') },
                    fields: entry_values,
                },
            ];
            // Write points and return promise
            return client.writePoints(points);
        },
    }); });
};
exports.connectTwitterInflux = function (db) {
    return connectInternal(db).then(function (client) { return ({
        client: client,
        addEntry: function (entry) {
            // Clean undefined entries
            var cleanedEntry = flat_1.default(entry);
            Object.keys(cleanedEntry).forEach(function (key) {
                var value = cleanedEntry[key];
                if (value === undefined)
                    delete cleanedEntry[key];
                else if (Array.isArray(value) && value.length === 0)
                    delete cleanedEntry[key];
            });
            // Define list of points to add
            var points = [
                {
                    measurement: 'tweets',
                    tags: {},
                    fields: cleanedEntry,
                },
            ];
            // Write points and return promise
            return client.writePoints(points);
        },
    }); });
};
