"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.twitterNdjson = void 0;
var winston_1 = require("../../config/winston");
var stream_1 = require("./stream");
var logger = winston_1.WinstonModuleLog('data.ndjson.twitter');
/**
 * Create a twitter helper providing option to add tweet to json via stream
 */
exports.twitterNdjson = function (prefix) {
    return {
        addTweet: function (tweet) {
            var now = new Date(tweet.created_at);
            var datestring = "" + now.getFullYear() + now.getMonth() + now.getDate();
            var filename = "twitter-" + prefix + "-" + datestring + ".ndjson.gz";
            var managedStream = stream_1.getStream(filename);
            managedStream.stream.write(tweet, function (err) {
                if (err)
                    logger.error(err);
            });
        },
        close: function () {
            return stream_1.closeAllStreams().then(function (results) {
                logger.info("Successfully closed " + results.filter(function (r) { return r.status === 'fulfilled'; }).length + "/" + results.length + " twitter streams");
            });
        },
    };
};
exports.default = exports.twitterNdjson;
