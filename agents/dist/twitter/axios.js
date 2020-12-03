"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
var axios_1 = __importDefault(require("axios"));
var api_1 = require("../config/api");
var TwitterAxios = function (token) {
    return axios_1.default.create({
        baseURL: api_1.TwitterApiConfig.baseUri,
        maxRedirects: 1,
        headers: {
            Authorization: "Bearer " + token,
        },
    });
};
exports.default = TwitterAxios;
