"use strict";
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
var __spreadArrays = (this && this.__spreadArrays) || function () {
    for (var s = 0, i = 0, il = arguments.length; i < il; i++) s += arguments[i].length;
    for (var r = Array(s), k = 0, i = 0; i < il; i++)
        for (var a = arguments[i], j = 0, jl = a.length; j < jl; j++, k++)
            r[k] = a[j];
    return r;
};
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.verifyRules = exports.getRules = exports.deleteRules = exports.addRules = void 0;
var _1 = require(".");
var api_1 = require("../config/api");
var winston_1 = require("../config/winston");
var error_1 = require("../error");
var axios_1 = __importDefault(require("./axios"));
// Define module logger
var logger = winston_1.WinstonModuleLog('twitter.rules');
var worldNewsUsers = [
    'AP',
    'WSJ',
    'BBCWorld',
    'BBCNews',
    'bbcbreaking',
    'CNN',
    'cnni',
    'cnnbrk',
    'nytimes',
    'washingtonpost',
    'WhiteHouse',
    'FoxNews',
    'NNSANews',
    'OANN',
    'VICE',
    'VICEnews',
    'abcWNN',
    'guardiannews',
    'ABC',
    'UN_News_Centre',
    'CBCNews',
    'WSJbusiness',
    'TheHackersNews',
    'BBCScienceNews',
];
var ethereumUsers = [
    'ethereum',
    'VitalikButerin',
    'BlockFiZac',
    'ethereumJoseph',
    'gavofyork',
    'koeppelmann',
    'evan_van_ness',
    'blockfi',
    'Consensys',
];
var cryptoExchangeUsers = [
    'coinbase',
    'coinbasepro',
    'CoinbaseSupport',
    'HuobiGlobal',
    'binance',
    'krakenfx',
    'BithumbGlobal',
    'bitfinex',
    'Bitstamp',
    'BitstampSupport',
    'bittrexexchange',
    'idexio',
    'kucoin',
];
var cryptoProjectUsers = [
    // crypto teams
    'LTCFoundation',
    'chainlink',
    'CardanoStiftung',
    'omgnetworkhq',
    'AttentionToken',
    'ripple',
    'StellarOrg',
    'OrchidProtocol',
    'block_one_',
    'AugurProject',
    'monero',
    'Tronfoundation',
    'eth_classic',
    'decredproject',
    'Algorand',
    'nano',
    'liskhq',
    'decentraland',
    'Bancor',
    'district0x',
    '"blockchain.com"',
    // defi
    'MakerDAO',
    'compoundfinance',
    '0xProject',
    'UniswapProtocol',
];
var cryptoInfluencerUsers = [
    'bitcoin',
    'SatoshiLite',
    // influencers
    'aantonop',
    'cz_binance',
    'officialmcafee',
    'naval',
    'rogerkver',
    'justinsuntron',
    'erikvoorhees',
    'brian_armstrong',
    'NickSzabo4',
    'kevinrose',
    'cdixon',
    'tuurdemeester',
    'whalepanda',
    'apompliano',
    'lopp',
    'barrysilbert',
    'adam3us',
    'venturecoinist',
];
var cryptoNewsUsers = [
    // crypto news
    'BitcoinMagazine',
    'BTCTN',
    'CoinMarketCap',
    'Cointelegraph',
    'ForbesCrypto',
    'crypto',
    'web3foundation',
];
// const cryptoKeywords = [
//   'crypto',
//   'cryptocurrency',
//   'crypto-currency',
//   'blockchain',
//   'bitcoin',
//   'ethereum',
//   'stellar',
//   'litecoin',
//   'decentralized',
//   'defi',
//   'decentralized finance',
//   'decentralized token',
//   'decentralized exchange',
//   'crypto revolution',
//   'crypto bubble',
// ];
// const cryptoHashtags = [
//   'ethereum',
//   'eth2',
//   'casper',
//   'proofofstake',
//   'vitalikbuterin',
//   'defi',
//   'cryptocurrency',
//   'bitcoin',
//   'ripple',
//   'stellar',
//   'lightningnetwork',
//   'web3',
//   'web3js',
//   'defi',
//   'crypto',
//   'blockchain',
//   'forex',
//   'money',
//   'bitcoinmining',
//   'trading',
//   'bitcoinnews',
//   'stocks',
//   'hodl',
//   'altcoin',
//   'mining',
//   'altcoios',
//   'finance',
//   'cryptonews',
//   'cryptotrading',
//   'cryptocurrencies',
//   'forextrader',
//   'trader',
// ];
// Query builder utility for twitter rule building
var qb = {
    from: function (values) { return values.map(function (u) { return "from:" + u; }); },
    to: function (values) { return values.map(function (u) { return "to:" + u; }); },
    hashtag: function (values) { return values.map(function (h) { return "#" + h; }); },
    or: function (values) { return values.join(' OR '); },
    sample: function (q, sample) { return "(" + q + ") sample:" + sample; },
    verified: function (q) { return q.concat(' is:verified'); },
};
// Define sample sizes in percentages
// const SampleSizes = {
//   userReply: 2,
//   hashtag: 1,
//   keyword: 1,
// };
var WorldNewsUserRule = {
    value: qb.or(qb.from(worldNewsUsers)),
    tag: 'world-news-user',
};
// const WorldNewsUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.to(worldNewsUsers)), SampleSizes.userReply),
//   tag: 'world-news-user-reply',
// };
var EthereumUserRule = {
    value: qb.or(qb.from(ethereumUsers)),
    tag: 'ethereum-user',
};
// const EthereumUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.to(ethereumUsers)), SampleSizes.userReply),
//   tag: 'ethereum-user-reply',
// };
var CryptoExchangeUserRule = {
    value: qb.or(qb.from(cryptoExchangeUsers)),
    tag: 'crypto-exchange-user',
};
// const CryptoExchangeUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.to(cryptoExchangeUsers)), SampleSizes.userReply),
//   tag: 'crypto-exchange-user-reply',
// };
var CryptoInfluencerUserRule = {
    value: qb.or(qb.from(cryptoInfluencerUsers)),
    tag: 'crypto-influencer-user',
};
// const CryptoInfluencerUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.to(cryptoInfluencerUsers)), SampleSizes.userReply),
//   tag: 'crypto-influencer-user-reply',
// };
var CryptoNewsUserRule = {
    value: qb.or(qb.from(cryptoNewsUsers)),
    tag: 'crypto-news-user',
};
// const CryptoNewsUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.from(cryptoNewsUsers)), SampleSizes.userReply),
//   tag: 'crypto-news-user-reply',
// };
var CryptoProjectUserRule = {
    value: qb.or(qb.from(cryptoProjectUsers)),
    tag: 'crypto-project-user',
};
// const CryptoProjectUserReplyRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.from(cryptoProjectUsers)), SampleSizes.userReply),
//   tag: 'crypto-project-user-reply',
// };
// const CryptoKeywordRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(cryptoKeywords), SampleSizes.keyword),
//   tag: 'crypto-keyword',
// };
// const CryptoHashtagRule: TwitterFilterRule = {
//   value: qb.sample(qb.or(qb.hashtag(cryptoHashtags)), SampleSizes.hashtag),
//   tag: 'crypto-hashtag',
// };
var AllRules = [
    WorldNewsUserRule,
    // WorldNewsUserReplyRule,
    EthereumUserRule,
    // EthereumUserReplyRule,
    CryptoExchangeUserRule,
    // CryptoExchangeUserReplyRule,
    CryptoInfluencerUserRule,
    // CryptoInfluencerUserReplyRule,
    CryptoNewsUserRule,
    // CryptoNewsUserReplyRule,
    CryptoProjectUserRule,
];
AllRules.forEach(function (rule) {
    if (rule.value.length > 512)
        throw new error_1.TESystemError("Rule " + rule.tag + " too long (" + rule.value.length + " out of max 512)");
});
/**
 * Add filter rules to Twitter Stream API
 * @param {TwitterFilterRule[]} rules   rule definitions to add
 * @returns {Promise<void>}
 */
exports.addRules = function (rules) {
    var body = {
        add: __spreadArrays(rules),
    };
    return axios_1.default(api_1.TwitterApiConfig.endpoints.filter.bearerToken)
        .post(api_1.TwitterApiConfig.endpoints.filter.rules, body)
        .then(function (res) {
        var _a, _b, _c;
        if (res.status !== 201)
            throw new _1.TwitterApiError("Failed to add rules " + ((_c = (_b = (_a = res.data) === null || _a === void 0 ? void 0 : _a.meta) === null || _b === void 0 ? void 0 : _b.summary) === null || _c === void 0 ? void 0 : _c.not_created) + " (status " + res.status + " - " + res.statusText + "): " + JSON.stringify(rules, null, 2));
        logger.info("Added " + rules.length + " rules to Twitter stream filters");
    })
        .catch(function (err) {
        logger.error("An error ocurred adding rules: " + JSON.stringify(rules, null, 2), { error: err });
        throw err;
    });
};
/**
 * Delete filter rules from Twitter Stream API
 * @param {string[]} ruleIDs  list of unique rule ids to remove
 */
exports.deleteRules = function (ruleIDs) {
    var body = {
        delete: {
            ids: __spreadArrays(ruleIDs),
        },
    };
    return axios_1.default(api_1.TwitterApiConfig.endpoints.filter.bearerToken)
        .post(api_1.TwitterApiConfig.endpoints.filter.rules, body)
        .then(function () { return logger.info("Deleted " + ruleIDs.length + " rules from Twitter stream filters"); })
        .catch(function (err) {
        logger.error('An error ocurred removing rules', { error: err });
        throw err;
    });
};
/**
 * Get all registered filter rules from Twitter API
 */
exports.getRules = function () {
    return axios_1.default(api_1.TwitterApiConfig.endpoints.filter.bearerToken)
        .get(api_1.TwitterApiConfig.endpoints.filter.rules)
        .then(function (res) { return (res.data.data || []); })
        .catch(function (err) {
        logger.error('An error occurred getting rules', { error: err });
        throw err;
    });
};
/**
 * Verify that all rules are registered in Twitter API
 */
exports.verifyRules = function () { return __awaiter(void 0, void 0, void 0, function () {
    var existingRules, rulesToDelete, rulesToAdd, allRuleValues, existingRuleValues;
    return __generator(this, function (_a) {
        switch (_a.label) {
            case 0:
                logger.debug('Started verification of twitter filtering rules');
                return [4 /*yield*/, exports.getRules()];
            case 1:
                existingRules = _a.sent();
                logger.debug("Found " + AllRules.length + " local rule definitions");
                logger.debug("Found " + existingRules.length + " remote rule definitions");
                rulesToDelete = [];
                rulesToAdd = [];
                allRuleValues = AllRules.map(function (r) { return r.value; });
                existingRuleValues = existingRules.map(function (r) { return r.value; });
                // Find rules values in Twitter API not in local definitions
                existingRules.forEach(function (existingRule) {
                    if (!allRuleValues.includes(existingRule.value))
                        rulesToDelete.push(existingRule.id);
                });
                // Find rules in local definitions not in Twitter API
                AllRules.forEach(function (rule) {
                    if (!existingRuleValues.includes(rule.value))
                        rulesToAdd.push(rule);
                });
                if (!(rulesToDelete.length > 0)) return [3 /*break*/, 3];
                logger.info("Deleting " + rulesToDelete.length + " rules...");
                return [4 /*yield*/, exports.deleteRules(rulesToDelete)];
            case 2:
                _a.sent();
                _a.label = 3;
            case 3:
                if (!(rulesToAdd.length > 0)) return [3 /*break*/, 5];
                logger.info("Adding " + rulesToAdd.length + " rules...");
                return [4 /*yield*/, exports.addRules(rulesToAdd)];
            case 4:
                _a.sent();
                _a.label = 5;
            case 5:
                logger.info('Twitter stream filtering rules verification successful');
                return [2 /*return*/];
        }
    });
}); };
