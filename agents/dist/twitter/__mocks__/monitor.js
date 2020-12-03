"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.default = jest.fn().mockImplementation(function (_a) {
    var onTweet = _a.onTweet, onClose = _a.onClose, onOpen = _a.onOpen;
    var count = 0;
    if (onOpen)
        onOpen();
    var interval = setInterval(function () {
        var tweet = {
            id: 'neioangiea',
            text: 'dididodo',
            created_at: new Date(Date.now() - 3248 * count).toISOString(),
            user_verified: false,
            rules: ['cool-rule'],
            user_tweets: count * 2,
            user_followers: count + 23,
            user_following: count + 39,
            user_listed: 0,
            user_id: 'nfeujanfliea',
            user_name: 'oaneraiongf',
            username: 'turealtwitterboi',
        };
        if (onTweet)
            onTweet(tweet);
        count += 1;
    }, 100);
    var disconnect = function () {
        clearInterval(interval);
        if (onClose)
            onClose();
        return Promise.resolve();
    };
    return disconnect;
});
