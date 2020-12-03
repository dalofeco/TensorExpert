"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.path_config = exports.version = exports.testing = exports.development = exports.production = void 0;
/**
 * env.ts by Dalofeco
 *
 * Contains all config for the environment
 */
var os_1 = __importDefault(require("os"));
exports.production = process.env.NODE_ENV === 'production';
exports.development = ['development', 'test-development'].includes(process.env.NODE_ENV || '');
exports.testing = ['test', 'test-development'].includes(process.env.NODE_ENV || '');
exports.version = '0.0.2';
var production_path_config = {
    logs: process.env.TE_LOGS || '',
    data: process.env.TE_DATA || '',
    ndjson_data: process.env.TE_NDJSON_DATA || '',
};
var testing_path_config = {
    logs: os_1.default.tmpdir(),
    data: os_1.default.tmpdir(),
    ndjson_data: os_1.default.tmpdir(),
};
exports.path_config = exports.testing ? testing_path_config : production_path_config;
