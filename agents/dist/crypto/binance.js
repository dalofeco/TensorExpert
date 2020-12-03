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
var __awaiter = (this && this.__awaiter) || function (thisArg, _arguments, P, generator) {
    function adopt(value) { return value instanceof P ? value : new P(function (resolve) { resolve(value); }); }
    return new (P || (P = Promise))(function (resolve, reject) {
        function fulfilled(value) { try { step(generator.next(value)); } catch (e) { reject(e); } }
        function rejected(value) { try { step(generator["throw"](value)); } catch (e) { reject(e); } }
        function step(result) { result.done ? resolve(result.value) : adopt(result.value).then(fulfilled, rejected); }
        step((generator = generator.apply(thisArg, _arguments || [])).next());
    });
};
var __generator = (this && this.__generator) || function (thisArg, body) {
    var _ = { label: 0, sent: function() { if (t[0] & 1) throw t[1]; return t[1]; }, trys: [], ops: [] }, f, y, t, g;
    return g = { next: verb(0), "throw": verb(1), "return": verb(2) }, typeof Symbol === "function" && (g[Symbol.iterator] = function() { return this; }), g;
    function verb(n) { return function (v) { return step([n, v]); }; }
    function step(op) {
        if (f) throw new TypeError("Generator is already executing.");
        while (_) try {
            if (f = 1, y && (t = op[0] & 2 ? y["return"] : op[0] ? y["throw"] || ((t = y["return"]) && t.call(y), 0) : y.next) && !(t = t.call(y, op[1])).done) return t;
            if (y = 0, t) op = [op[0] & 2, t.value];
            switch (op[0]) {
                case 0: case 1: t = op; break;
                case 4: _.label++; return { value: op[1], done: false };
                case 5: _.label++; y = op[1]; op = [0]; continue;
                case 7: op = _.ops.pop(); _.trys.pop(); continue;
                default:
                    if (!(t = _.trys, t = t.length > 0 && t[t.length - 1]) && (op[0] === 6 || op[0] === 2)) { _ = 0; continue; }
                    if (op[0] === 3 && (!t || (op[1] > t[0] && op[1] < t[3]))) { _.label = op[1]; break; }
                    if (op[0] === 6 && _.label < t[1]) { _.label = t[1]; t = op; break; }
                    if (t && _.label < t[2]) { _.label = t[2]; _.ops.push(op); break; }
                    if (t[2]) _.ops.pop();
                    _.trys.pop(); continue;
            }
            op = body.call(thisArg, _);
        } catch (e) { op = [6, e]; y = 0; } finally { f = t = 0; }
        if (op[0] & 5) throw op[1]; return { value: op[0] ? op[1] : void 0, done: true };
    }
};
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.subscribeTicker = void 0;
var axios_1 = __importDefault(require("axios"));
var winston_1 = require("../config/winston");
var influx_1 = require("../config/influx");
var api_1 = require("../config/api");
var crypto_1 = require("./crypto");
var agent_1 = require("../agent");
var websocket_1 = require("./websocket");
var crypto_2 = require("../data/ndjson/crypto");
var logger = winston_1.WinstonModuleLog('binance.agent');
var validateRawPriceTick = function (msg) {
    if (!msg || !msg.stream || !msg.data)
        return false;
    return ['E', 'p', 'P', 'w', 'x', 'c', 'Q', 'b', 'B', 'a', 'A', 'o', 'h', 'l', 'v', 'q', 'O', 'C', 'n'].every(function (key) {
        return Object.keys(msg.data || {}).includes(key) &&
            !!msg.data &&
            !!msg.data[key];
    });
};
/**
 * Parses a raw price tick
 * @param { Partial<BinanceRawPriceTickEntry> } msg   raw message can be anything
 * @returns { [ BinancePriceTickEntry, string ] }     price tick entry and currency pair
 * @throws { AgentMessageError | AgentError }
 */
var parseRawPriceTick = function (msg) {
    // Proper ticker message
    if (!validateRawPriceTick(msg)) {
        logger.warning("Got invalid message: " + JSON.stringify(msg, null, 2));
        throw new agent_1.AgentMessageError('Got invalid message from Binance websocket', msg);
    }
    var validatedMsg = msg.data;
    // Get the currency pair
    var productID = msg.stream.split('@')[0];
    var currencyPair = Object.values(crypto_1.CurrencyPairs).find(function (c) { return c.toUpperCase().replace('-', '') === productID.toUpperCase(); });
    if (!currencyPair)
        throw new agent_1.AgentError('Currency pair unsupported');
    // Extract fields from ticker message
    var time = parseFloat("" + validatedMsg.E);
    var price_delta_24h = parseFloat("" + validatedMsg.p);
    var price_delta_pct_24h = parseFloat("" + validatedMsg.P);
    var weighted_avg_price_24h = parseFloat("" + validatedMsg.w);
    var first_price_24h = parseFloat("" + validatedMsg.x);
    var price = parseFloat("" + validatedMsg.c);
    var amount = parseFloat("" + validatedMsg.Q);
    var best_bid = parseFloat("" + validatedMsg.b);
    var best_bid_amount = parseFloat("" + validatedMsg.B);
    var best_ask = parseFloat("" + validatedMsg.a);
    var best_ask_amount = parseFloat("" + validatedMsg.A);
    var open_price_24h = parseFloat("" + validatedMsg.o);
    var high_price_24h = parseFloat("" + validatedMsg.h);
    var low_price_24h = parseFloat("" + validatedMsg.l);
    var base_volume_24h = parseFloat("" + validatedMsg.v);
    var volume_24h = parseFloat("" + validatedMsg.q);
    var stats_open_time = parseFloat("" + validatedMsg.O);
    var stats_close_time = parseFloat("" + validatedMsg.C);
    var total_trades = parseFloat("" + validatedMsg.n);
    // Create db entry
    var tickerEntry = {
        time: time,
        price_delta_24h: price_delta_24h,
        price_delta_pct_24h: price_delta_pct_24h,
        weighted_avg_price_24h: weighted_avg_price_24h,
        first_price_24h: first_price_24h,
        price: price,
        amount: amount,
        best_bid: best_bid,
        best_bid_amount: best_bid_amount,
        best_ask: best_ask,
        best_ask_amount: best_ask_amount,
        open_price_24h: open_price_24h,
        high_price_24h: high_price_24h,
        low_price_24h: low_price_24h,
        base_volume_24h: base_volume_24h,
        volume_24h: volume_24h,
        stats_open_time: stats_open_time,
        stats_close_time: stats_close_time,
        total_trades: total_trades,
    };
    return [tickerEntry, currencyPair];
};
/**
 * Get supported products from Binance API and local definitions
 * @returns {Promise<string[]>} list of product ids (currency pairs)
 */
var getBinanceProducts = function () {
    // Get supported product ids from api
    return axios_1.default
        .get(api_1.BinanceApiConfig.baseUri + "/api/v3/exchangeInfo")
        .then(function (res) { return res.data; })
        .then(function (exchangeInfo) { return exchangeInfo.symbols.map(function (symbolData) { return symbolData.symbol; }); })
        .then(function (symbolIDs) {
        var allowedIDs = Object.values(crypto_1.CurrencyPairs).map(function (currencyPair) { return currencyPair.replace('-', ''); });
        return symbolIDs.filter(function (symbolID) { return allowedIDs.includes(symbolID); });
    });
};
/**
 * Subscribes to ticker stream
 * @param {BinanceTickerAgentHandlers} handlers  agent event handlers
 * @returns {Promise<BinanceAgent>}
 */
exports.subscribeTicker = function (handlers) {
    // Connect to influx database
    // const { addEntry } = await connectCryptoInflux(binanceDatabase);
    return getBinanceProducts().then(function (productIDs) {
        if (productIDs.length === 0)
            throw new Error('No currency pairs provided for binance agent!');
        // Define currency pairs string for uri
        var productIDsString = productIDs
            .map(function (p) { return p + "@ticker"; })
            .join('/')
            .toLowerCase();
        // Define subscription uri from currency pairs
        var subscriptionURI = api_1.BinanceApiConfig.wsUri + "/stream?streams=" + productIDsString;
        /**
         * Define websocket message handler to parse ticks
         * @param {any} msg  message to parse
         */
        var onMessage = function (msg) {
            var _a = parseRawPriceTick(msg), tickEntry = _a[0], currencyPair = _a[1];
            handlers.onTickerEntry(tickEntry, currencyPair);
        };
        // Define websocket agent handlers
        var wsHandlers = {
            onOpen: function () { return (handlers.onOpen ? handlers.onOpen() : undefined); },
            onMessage: onMessage,
            onClose: function () { return (handlers.onClose ? handlers.onClose : undefined); },
        };
        // Create websocket agent and return binance agent
        var wsAgent = websocket_1.websocketAgent('Binance', subscriptionURI, wsHandlers);
        var agent = __assign({}, wsAgent);
        return agent;
    });
};
/**
 * Default config defines data handler for default agent subscriptions
 * @returns {BinanceAgent}
 */
exports.default = (function () { return __awaiter(void 0, void 0, void 0, function () {
    var _a, addTickerEntry, close, handlers, wsAgent, stop, binanceAgent;
    return __generator(this, function (_b) {
        switch (_b.label) {
            case 0: return [4 /*yield*/, crypto_2.cryptoNdjson(influx_1.binanceDatabase)];
            case 1:
                _a = _b.sent(), addTickerEntry = _a.addTickerEntry, close = _a.close;
                handlers = {
                    onTickerEntry: addTickerEntry,
                };
                return [4 /*yield*/, exports.subscribeTicker(handlers)];
            case 2:
                wsAgent = _b.sent();
                stop = function () {
                    return wsAgent
                        .disconnect()
                        .then(function () { return close(); })
                        .then(function () { return undefined; });
                };
                binanceAgent = __assign(__assign({}, wsAgent), { disconnect: stop });
                return [2 /*return*/, binanceAgent];
        }
    });
}); });
