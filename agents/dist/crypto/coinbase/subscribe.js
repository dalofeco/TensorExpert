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
Object.defineProperty(exports, "__esModule", { value: true });
exports.createSubscription = void 0;
var api_1 = require("../../config/api");
var winston_1 = require("../../config/winston");
var websocket_1 = require("../websocket");
var crypto_1 = require("../../data/ndjson/crypto");
var agent_1 = require("../../agent");
var book_1 = require("./book");
var ticker_1 = require("./ticker");
var products_1 = require("./products");
var utils_1 = require("../../utils");
// Define module logger
var logger = winston_1.WinstonModuleLog('crypto.coinbase');
/**
 * Subscribe to specified channels via websocket api
 * @param {string[]} channels     channels to subscribe to (full, ticker...)
 * @param {string[]} productIds   currency pairs of interest
 * @param {CoinbaseSubscriptionHandlers} handlers
 * @returns {WebsocketAgent} disconnect function
 */
exports.createSubscription = function (channels, productIds, handlers) { return __awaiter(void 0, void 0, void 0, function () {
    var fullSequences, fetchOrderBook, onSubscriptionsMsg, onBookMsg, onTickerMsg, onMessage, onOpen, onClose, wsHandlers, wsAgent, orderBookFetches, disconnect;
    return __generator(this, function (_a) {
        fullSequences = {};
        productIds.forEach(function (pid) {
            fullSequences[pid] = -1;
        });
        fetchOrderBook = function (productId, _attempt) {
            if (_attempt === void 0) { _attempt = 1; }
            // Get snapshot handler needed for full channel
            var snapshotHandler = handlers.onOrderSnapshot;
            if (!snapshotHandler)
                throw new agent_1.AgentError('No order book snapshot handler provided!');
            return book_1.getOrderBook(productId)
                .then(function (book) { return snapshotHandler(book, productId); })
                .then(function () { return logger.info("Fetched " + productId + " order book"); })
                .catch(function (err) {
                logger.error("Failed to get order book for " + productId + "! Retrying...", { error: err });
                throw err;
            });
        };
        onSubscriptionsMsg = function (msg) {
            logger.debug('Got subscriptions msg from Coinbase');
            var channelNames = Array.isArray(msg.channels) ? msg.channels.map(function (c) { return c.name; }) : [];
            if (handlers.onSubscribe)
                handlers.onSubscribe(channelNames);
        };
        onBookMsg = function (msg, _ws) {
            // Add price entry
            try {
                var _a = book_1.parseBookMessage(msg), bookMessage = _a[0], currencyPair_1 = _a[1];
                // Must be next message in sequence, or first (sequence === -1)
                if (fullSequences[currencyPair_1] === bookMessage.sequence - 1 || fullSequences[currencyPair_1] === -1) {
                    // Update sequence number for currency pair and handle message
                    fullSequences[currencyPair_1] = bookMessage.sequence;
                    if (handlers.onBookMessage)
                        handlers.onBookMessage(bookMessage, currencyPair_1);
                }
                else {
                    logger.warning("Got out of order sequence for " + currencyPair_1 + "; refetching order book");
                    utils_1.retryTask("Order book for " + currencyPair_1, function () { return fetchOrderBook(currencyPair_1); }, 10, 1000);
                }
            }
            catch (err) {
                logger.error('Error handling order book message', { error: err });
            }
        };
        onTickerMsg = function (msg) {
            // Add price entry
            try {
                var _a = ticker_1.parseTickerMessage(msg), tickerEntry = _a[0], currencyPair = _a[1];
                if (handlers.onTickerEntry)
                    handlers.onTickerEntry(tickerEntry, currencyPair);
            }
            catch (err) {
                logger.error('Error handling ticker entry', { error: err });
            }
        };
        onMessage = function (msg, ws) {
            try {
                // Subscription/unsubscription message
                if (msg && msg.type === 'subscriptions')
                    return onSubscriptionsMsg(msg);
                if (msg && msg.type === 'ticker')
                    return onTickerMsg(msg);
                if (msg && msg.type)
                    return onBookMsg(msg, ws);
                // Message type not handled
                logger.debug("Unknown message: " + JSON.stringify(msg, null, 2));
                return undefined;
            }
            catch (err) {
                logger.error('An error occurred handling a message', { error: err });
                return undefined;
            }
        };
        onOpen = function (websocket) {
            logger.debug('Opened new websocket connection to Coinbase');
            var subscriptionMsg = JSON.stringify({
                type: 'subscribe',
                product_ids: productIds,
                channels: channels,
            });
            websocket.send(subscriptionMsg);
            logger.debug("Sent " + channels + " subscription message to Coinbase for " + productIds);
            if (handlers.onOpen)
                handlers.onOpen();
        };
        onClose = function (code, reason) {
            logger.debug("Closed " + channels + " websocket connection with Coinbase (" + code + ")");
            if (handlers.onClose)
                handlers.onClose(code, reason);
        };
        wsHandlers = {
            onOpen: onOpen,
            onMessage: onMessage,
            onClose: onClose,
        };
        wsAgent = websocket_1.websocketAgent('Coinbase', api_1.CoinbaseApiConfig.wsUri, wsHandlers);
        // Get order book snapshot if subscribed to full
        if (channels.includes('full')) {
            orderBookFetches = productIds.map(function (pid) { return function () { return fetchOrderBook(pid); }; });
            utils_1.retryTasks('Coinbase Order Book Fetches', orderBookFetches, 10, 1000);
        }
        disconnect = function () {
            // Send unsubscription message
            var unsubscriptionMsg = JSON.stringify({
                type: 'unsubscribe',
                product_ids: productIds,
                channels: channels,
            });
            if (wsAgent.socket) {
                wsAgent.socket.send(unsubscriptionMsg);
                logger.debug('Sent unsubscription message');
            }
            return wsAgent.disconnect();
        };
        return [2 /*return*/, __assign(__assign({}, wsAgent), { disconnect: disconnect })];
    });
}); };
exports.default = (function () { return __awaiter(void 0, void 0, void 0, function () {
    var _a, addTickerEntry, addOrderBookSnapshot, addOrderMessage, close, channels, productIds, handlers, wsAgent, stop, coinbaseAgent;
    return __generator(this, function (_b) {
        switch (_b.label) {
            case 0: return [4 /*yield*/, crypto_1.cryptoNdjson('coinbase')];
            case 1:
                _a = _b.sent(), addTickerEntry = _a.addTickerEntry, addOrderBookSnapshot = _a.addOrderBookSnapshot, addOrderMessage = _a.addOrderMessage, close = _a.close;
                channels = ['full', 'ticker'];
                return [4 /*yield*/, products_1.getCoinbaseProducts()];
            case 2:
                productIds = _b.sent();
                handlers = {
                    onTickerEntry: addTickerEntry,
                    onBookMessage: addOrderMessage,
                    onOrderSnapshot: addOrderBookSnapshot,
                };
                return [4 /*yield*/, exports.createSubscription(channels, productIds, handlers)];
            case 3:
                wsAgent = _b.sent();
                stop = function () {
                    return wsAgent
                        .disconnect()
                        .then(function () { return close(); })
                        .then(function () { return undefined; });
                };
                coinbaseAgent = __assign(__assign({}, wsAgent), { disconnect: stop });
                return [2 /*return*/, coinbaseAgent];
        }
    });
}); });
