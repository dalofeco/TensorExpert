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
exports.filteredTwitterAgent = exports.sampledTwitterAgent = exports.twitterAgent = void 0;
var winston_1 = require("../config/winston");
var monitor_1 = require("./monitor");
var twitter_1 = __importDefault(require("../data/ndjson/twitter"));
var rules_1 = require("./rules");
// Define module logger
var logger = winston_1.WinstonModuleLog('twitter.agent');
exports.twitterAgent = function (handlers, filters, monitor, typeTag) {
    if (filters === void 0) { filters = []; }
    if (typeTag === void 0) { typeTag = 'generic'; }
    return __awaiter(void 0, void 0, void 0, function () {
        var totalProcessedTweets, intervalProcessedTweets, progressInterval, interval, onOpen, onTweet, onClose, disconnectTwitter, disconnect, agent;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0:
                    totalProcessedTweets = 0;
                    intervalProcessedTweets = 0;
                    interval = 60000;
                    onOpen = function () {
                        // Set progress interval
                        progressInterval = setInterval(function () {
                            logger.info("Processed " + intervalProcessedTweets + "/" + totalProcessedTweets + " " + typeTag + " tweets in the last " + interval / 1000 + " seconds");
                            intervalProcessedTweets = 0;
                        }, interval);
                        logger.info("Twitter " + typeTag + " agent connected");
                        // Call on open handler
                        if (handlers.onOpen)
                            handlers.onOpen();
                    };
                    onTweet = function (tweet) {
                        if (filters.every(function (filter) { return filter(tweet); })) {
                            totalProcessedTweets += 1;
                            intervalProcessedTweets += 1;
                            handlers.onTweet(tweet);
                        }
                    };
                    onClose = function () {
                        if (progressInterval) {
                            clearInterval(progressInterval);
                            progressInterval = undefined;
                        }
                        if (handlers.onClose)
                            handlers.onClose();
                    };
                    return [4 /*yield*/, monitor({
                            onTweet: onTweet,
                            onOpen: onOpen,
                            onClose: onClose,
                        })];
                case 1:
                    disconnectTwitter = _a.sent();
                    disconnect = function () {
                        return disconnectTwitter();
                    };
                    agent = {
                        disconnect: disconnect,
                    };
                    return [2 /*return*/, agent];
            }
        });
    });
};
exports.sampledTwitterAgent = function (handlers) {
    var twitterNdjsonHelper = twitter_1.default('sampled');
    var userFilter = function (tweet) {
        return tweet.user_followers > 100 && tweet.user_following > 100;
    };
    var allHandlers = __assign(__assign({}, handlers), { onTweet: twitterNdjsonHelper.addTweet });
    return exports.twitterAgent(allHandlers, [userFilter], monitor_1.monitorSampledAgent, 'sampled');
};
exports.filteredTwitterAgent = function (handlers) {
    var twitterNdjsonHelper = twitter_1.default('filtered');
    var allHandlers = __assign(__assign({}, handlers), { onTweet: twitterNdjsonHelper.addTweet });
    return rules_1.verifyRules().then(function () { return exports.twitterAgent(allHandlers, [], monitor_1.monitorFilteredAgent, 'filtered'); });
};
