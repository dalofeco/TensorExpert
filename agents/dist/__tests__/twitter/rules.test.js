"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    Object.defineProperty(o, k2, { enumerable: true, get: function() { return m[k]; } });
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || function (mod) {
    if (mod && mod.__esModule) return mod;
    var result = {};
    if (mod != null) for (var k in mod) if (k !== "default" && Object.prototype.hasOwnProperty.call(mod, k)) __createBinding(result, mod, k);
    __setModuleDefault(result, mod);
    return result;
};
Object.defineProperty(exports, "__esModule", { value: true });
var TwitterRules = __importStar(require("../../twitter/rules"));
describe('twitter stream filtering rules', function () {
    jest.mock('../../config/api', function () {
        return {
            TwitterAPI: {
                base_uri: 'https://api.twitter.com',
                bearer_token: "Bearer: " + (process.env.TWITTER_BEARER_TOKEN || ''),
                endpoints: {
                    stream: '/2/tweets/search/stream',
                    rules: '/2/tweets/search/stream/rules?dry_run=true',
                },
            },
        };
    });
    test('add rule', function () {
        return expect(TwitterRules.addRules([{ value: 'testrule', tag: 'dada-dodo' }])).resolves.toBeUndefined();
    });
    test('get rules', function () {
        return TwitterRules.getRules().then(function (rules) {
            expect(typeof rules).toMatch('object');
        });
    });
    test('verify rules', function () {
        return expect(TwitterRules.verifyRules()).resolves.toBeUndefined();
    });
});
