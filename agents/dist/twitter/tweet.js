"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.zero = exports.parseRawTweet = exports.tweetFields = exports.tweetMandatoryFields = void 0;
var _1 = require(".");
var winston_1 = require("../config/winston");
exports.tweetMandatoryFields = [
    'id',
    'user_id',
    'username',
    'user_name',
    'user_followers',
    'user_following',
    'user_tweets',
    'text',
    'created_at',
];
exports.tweetFields = {
    'tweet.fields': 'author_id,context_annotations,created_at,entities,geo,lang,source',
    'user.fields': 'id,created_at,username,name,verified,public_metrics',
    expansions: 'author_id',
};
var logger = winston_1.WinstonModuleLog('twitter.tweet');
exports.parseRawTweet = function (raw) {
    var _a, _b, _c, _d, _e, _f, _g, _h, _j, _k, _l, _m, _o, _p, _q, _r, _s, _t, _u, _v;
    try {
        var rawTweetData = raw;
        var rawTweet_1 = rawTweetData.data;
        var rawTweetExpansions = rawTweetData.includes;
        var rawTweetRules = rawTweetData.matching_rules;
        if (!rawTweet_1 || !rawTweetExpansions)
            throw new _1.RawTweetParseError("Insufficient tweet data: " + JSON.stringify(rawTweetData, null, 2));
        // Get and mandate author
        var author = (_a = rawTweetExpansions.users) === null || _a === void 0 ? void 0 : _a.find(function (u) { return u.id === rawTweet_1.author_id; });
        if (!author)
            throw new _1.RawTweetParseError("No author information found in tweet! - " + JSON.stringify(rawTweet_1, null, 2));
        // Parse location
        var tweetLocation = void 0;
        if (rawTweet_1.geo)
            tweetLocation = {
                place_id: (_b = rawTweet_1.geo) === null || _b === void 0 ? void 0 : _b.place_id,
                type: (_d = (_c = rawTweet_1.geo) === null || _c === void 0 ? void 0 : _c.coordinates) === null || _d === void 0 ? void 0 : _d.type,
                coordinates: (_f = (_e = rawTweet_1.geo) === null || _e === void 0 ? void 0 : _e.coordinates) === null || _f === void 0 ? void 0 : _f.coordinates,
            };
        var parsedTweet_1 = {
            id: rawTweet_1.id,
            user_id: rawTweet_1.author_id,
            username: author.username,
            user_name: author.name,
            user_followers: ((_g = author.public_metrics) === null || _g === void 0 ? void 0 : _g.followers_count) || 0,
            user_following: ((_h = author.public_metrics) === null || _h === void 0 ? void 0 : _h.following_count) || 0,
            user_tweets: ((_j = author.public_metrics) === null || _j === void 0 ? void 0 : _j.tweet_count) || 0,
            user_listed: ((_k = author.public_metrics) === null || _k === void 0 ? void 0 : _k.listed_count) || 0,
            user_verified: author.verified,
            text: rawTweet_1.text,
            created_at: rawTweet_1.created_at,
            annotations: (_m = (_l = rawTweet_1.entities) === null || _l === void 0 ? void 0 : _l.annotations) === null || _m === void 0 ? void 0 : _m.map(function (a) { return ({
                probability: a.probability,
                type: a.type,
                text: a.normalized_text,
            }); }),
            mentions: (_p = (_o = rawTweet_1.entities) === null || _o === void 0 ? void 0 : _o.mentions) === null || _p === void 0 ? void 0 : _p.map(function (m) { return m.username; }),
            cashtags: (_r = (_q = rawTweet_1.entities) === null || _q === void 0 ? void 0 : _q.cashtags) === null || _r === void 0 ? void 0 : _r.map(function (c) { return c.tag; }),
            hashtags: (_t = (_s = rawTweet_1.entities) === null || _s === void 0 ? void 0 : _s.hashtags) === null || _t === void 0 ? void 0 : _t.map(function (h) { return h.tag; }),
            urls: (_v = (_u = rawTweet_1.entities) === null || _u === void 0 ? void 0 : _u.urls) === null || _v === void 0 ? void 0 : _v.map(function (u) { return u.url; }),
            location: tweetLocation,
            lang: rawTweet_1.lang,
            source: rawTweet_1.source,
            rules: rawTweetRules ? rawTweetRules.map(function (rule) { return rule.tag; }) : [],
        };
        // Assert mandatory fields have a value
        exports.tweetMandatoryFields.forEach(function (key) {
            if (parsedTweet_1[key] === undefined)
                throw new _1.RawTweetParseError("No " + key + " information found in tweet; skipping...");
        });
        var validatedTweet = parsedTweet_1;
        return validatedTweet;
    }
    catch (err) {
        if (err instanceof _1.RawTweetParseError)
            logger.debug("Ignoring tweet due to parse error: " + err.message);
        else
            logger.warning('Ignoring tweet due to unknown error', { error: err });
        return undefined;
    }
};
exports.zero = 0;
