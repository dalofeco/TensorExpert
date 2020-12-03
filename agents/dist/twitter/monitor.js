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
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.monitorSampledAgent = exports.monitorFilteredAgent = void 0;
var api_1 = require("../config/api");
var axios_1 = __importDefault(require("./axios"));
var winston_1 = require("../config/winston");
var _1 = require(".");
var agent_1 = require("../agent");
var tweet_1 = require("./tweet");
/**
 * Construct a monitor filtered agent
 * @param {MonitorTwitterHandlers} handlers
 * @returns promise resolving to async disconnect function
 */
var monitorAgent = function (name, handlers, endpoint, twitterToken) {
    var logger = winston_1.WinstonModuleLog('twitter.monitor');
    /**
     * Handle stream errors
     * @param {Error} err
     */
    var onError = function (err) {
        logger.debug("Got error from " + name + " Twitter API", { error: err });
    };
    /**
     * Handle stream data chunk
     * @param {any} chunk
     */
    var onData = function (chunk) {
        // Handle undefined data
        if (!chunk) {
            logger.warning("Got no data in " + name + " data handler function!");
            return;
        }
        var rawData = chunk.toString();
        var jsonData;
        try {
            jsonData = JSON.parse(rawData);
        }
        catch (err) {
            logger.warning('Failed to parse JSON data');
        }
        // Only if data was parsed
        if (jsonData) {
            // Check errors supplied via stream
            if (jsonData.errors) {
                logger.error("Got " + jsonData.errors.length + " errors from " + name + " twitter stream");
                jsonData.errors.map(function (err) { return logger.error(JSON.stringify(err, null, 2)); });
                return;
            }
            // Parse tweet and invoke handler
            var tweet = tweet_1.parseRawTweet(jsonData);
            if (tweet)
                handlers.onTweet(tweet);
        }
    };
    /**
     * Handle twitter stream close event
     * @param {Error | null | undefined} err
     */
    var onClose = function (err) {
        if (err)
            logger.error("Closed " + name + " twitter monitoring connection with error", { error: err });
        logger.info("Disconnected from " + name + " Twitter API");
        if (handlers.onClose)
            handlers.onClose();
    };
    // Verify filter rules and request monitor subscription
    return axios_1.default(twitterToken)
        .get(endpoint, {
        params: __assign({}, tweet_1.tweetFields),
        responseType: 'stream',
        timeout: 31000,
    })
        .then(function (res) {
        if (res.status !== 200)
            throw new _1.TwitterApiError("Invalid response code when initiating " + name + " stream!");
        logger.info("Initiated connection with " + name + " Twitter API (" + res.status + ")");
        var stream = res.data;
        var heartbeatsSinceData = 0;
        var heartbeatsTimeout = 60; // 20 mins
        var onRawData = function (raw) {
            var rawData = raw.toString();
            // Handle heartbeat
            if (rawData.length === 2 && rawData[0] === '\r' && rawData[1] === '\n') {
                heartbeatsSinceData += 1;
                logger.debug("Got " + name + " heartbeat " + heartbeatsSinceData);
                if (heartbeatsSinceData > heartbeatsTimeout) {
                    logger.warning("Disconnecting " + name + " after " + heartbeatsTimeout + " heartbeats with no data");
                    stream.destroy();
                }
            }
            else {
                heartbeatsSinceData = 0;
                onData(raw);
            }
        };
        // Define stream handlers
        stream.on('data', onRawData);
        stream.on('error', onError);
        stream.on('close', onClose);
        // Call on open handler
        if (handlers.onOpen)
            handlers.onOpen();
        var stop = function () {
            return new Promise(function (resolve) {
                stream.on('error', function (err) { return logger.warning("Stream " + name + " error on closing", { error: err }); });
                stream.on('close', function (err) {
                    onClose(err);
                    resolve();
                });
                stream.destroy(new Error("Client closed " + name + " connection"));
            });
        };
        return stop;
    })
        .catch(function (err) {
        if (err.response) {
            if (err.response.status === 400) {
                logger.warning("Not authenticated to " + name + " API!");
                throw new _1.TwitterApiError("Not authenticated to " + name + " API!");
            }
            if (err.response.status === 429) {
                logger.warning("Twitter API " + name + " is imposing rate limiting.");
                throw new _1.TwitterRateLimitingError("Twitter API " + name + " is imposing rate limiting.");
            }
        }
        logger.error("An unknown error occurred with the " + name + " twitter stream.", { error: err });
        throw new agent_1.AgentError("An unknown error occurred with the " + name + " twitter stream.");
    });
};
exports.monitorFilteredAgent = function (handlers) {
    return monitorAgent('filter', handlers, api_1.TwitterApiConfig.endpoints.filter.stream, api_1.TwitterApiConfig.endpoints.filter.bearerToken);
};
exports.monitorSampledAgent = function (handlers) {
    return monitorAgent('sample', handlers, api_1.TwitterApiConfig.endpoints.sample.stream, api_1.TwitterApiConfig.endpoints.sample.bearerToken);
};
