"use strict";
var __extends = (this && this.__extends) || (function () {
    var extendStatics = function (d, b) {
        extendStatics = Object.setPrototypeOf ||
            ({ __proto__: [] } instanceof Array && function (d, b) { d.__proto__ = b; }) ||
            function (d, b) { for (var p in b) if (Object.prototype.hasOwnProperty.call(b, p)) d[p] = b[p]; };
        return extendStatics(d, b);
    };
    return function (d, b) {
        extendStatics(d, b);
        function __() { this.constructor = d; }
        d.prototype = b === null ? Object.create(b) : (__.prototype = b.prototype, new __());
    };
})();
Object.defineProperty(exports, "__esModule", { value: true });
exports.RawTweetParseError = exports.TwitterRateLimitingError = exports.TwitterApiError = exports.TweetProps = void 0;
/* eslint-disable @typescript-eslint/lines-between-class-members */
var error_1 = require("../error");
var TweetClass = /** @class */ (function () {
    function TweetClass() {
        this.id = '';
        this.user_id = '';
        this.username = '';
        this.user_name = '';
        this.user_followers = 0;
        this.user_following = 0;
        this.user_tweets = 0;
        this.user_listed = 0;
        this.user_verified = false;
        this.text = '';
        this.created_at = '';
        this.rules = [];
    }
    return TweetClass;
}());
exports.TweetProps = Object.keys(new TweetClass());
var TwitterApiError = /** @class */ (function (_super) {
    __extends(TwitterApiError, _super);
    function TwitterApiError(message) {
        var _this = _super.call(this, message) || this;
        Object.setPrototypeOf(_this, TwitterApiError.prototype);
        return _this;
    }
    return TwitterApiError;
}(error_1.TEError));
exports.TwitterApiError = TwitterApiError;
var TwitterRateLimitingError = /** @class */ (function (_super) {
    __extends(TwitterRateLimitingError, _super);
    function TwitterRateLimitingError(message) {
        var _this = _super.call(this, message) || this;
        Object.setPrototypeOf(_this, TwitterRateLimitingError.prototype);
        return _this;
    }
    return TwitterRateLimitingError;
}(TwitterApiError));
exports.TwitterRateLimitingError = TwitterRateLimitingError;
var RawTweetParseError = /** @class */ (function (_super) {
    __extends(RawTweetParseError, _super);
    function RawTweetParseError(message) {
        var _this = _super.call(this, message) || this;
        Object.setPrototypeOf(_this, RawTweetParseError.prototype);
        return _this;
    }
    return RawTweetParseError;
}(TwitterApiError));
exports.RawTweetParseError = RawTweetParseError;
