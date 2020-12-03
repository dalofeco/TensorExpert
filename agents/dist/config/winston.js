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
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.WinstonModuleLog = exports.WinstonStream = void 0;
var path_1 = __importDefault(require("path"));
var winston_1 = __importDefault(require("winston"));
var uuid_1 = require("uuid");
var config = __importStar(require("./env"));
var env_1 = require("./env");
require("winston-daily-rotate-file");
// Give all log messages a uuid with this formatter
var uuidFormatter = winston_1.default.format(function (info) {
    var newInfo = __assign({}, info);
    newInfo.id = uuid_1.v4();
    return newInfo;
})();
// Define log levels
var logLevel = 'info';
if (config.development)
    logLevel = 'debug';
else if (config.testing)
    logLevel = 'warning';
// Define logger options for console
var options = {
    console: {
        level: logLevel,
        handleExceptions: false,
        format: winston_1.default.format.combine(winston_1.default.format.timestamp({ format: 'YYYY-MM-DD HH:mm:ss' }), winston_1.default.format.printf(function (_a) {
            var timestamp = _a.timestamp, message = _a.message, service = _a.service, module = _a.module, level = _a.level, error = _a.error, noStack = _a.noStack;
            return "[" + service + " " + module + " " + level.toUpperCase() + "] " + timestamp + " - " + message + (error && noStack ? ": [" + error.name + "]: " + error.message : '') + (error && !noStack && error.stack ? "\n" + error.stack : '');
        })),
    },
};
// Define winston logger transports
var transports = [];
// Always console logging
transports.push(new winston_1.default.transports.Console(options.console));
// PRODUCTION
if (config.production) {
    // Info file log with monthly rotation
    transports.push(new winston_1.default.transports.DailyRotateFile({
        filename: path_1.default.join(env_1.path_config.logs, 'tensorexpert-info-%DATE%.log'),
        format: winston_1.default.format.combine(uuidFormatter, winston_1.default.format.timestamp(), winston_1.default.format.json()),
        datePattern: 'YYYY-MM-DD',
        zippedArchive: true,
        maxSize: '20m',
        maxFiles: '30d',
        level: 'info',
    }));
    // Error file log with monthly rotation
    transports.push(new winston_1.default.transports.DailyRotateFile({
        filename: path_1.default.join(env_1.path_config.logs, 'tensorexpert-error-%DATE%.log'),
        format: winston_1.default.format.combine(uuidFormatter, winston_1.default.format.timestamp(), winston_1.default.format.json()),
        datePattern: 'YYYY-MM-DD',
        zippedArchive: true,
        maxSize: '20m',
        maxFiles: '30d',
        level: 'error',
    }));
    // Debug file log with daily rotation
    transports.push(new winston_1.default.transports.DailyRotateFile({
        filename: path_1.default.join(env_1.path_config.logs, 'tensorexpert-debug-%DATE%.log'),
        format: winston_1.default.format.combine(uuidFormatter, winston_1.default.format.timestamp(), winston_1.default.format.json()),
        datePattern: 'YYYY-MM-DD',
        zippedArchive: true,
        maxSize: '20m',
        maxFiles: '1d',
        level: 'debug',
    }));
}
// DEVELOPMENT
if (config.development && !config.testing) {
    // Error file log with rotation
    transports.push(new winston_1.default.transports.DailyRotateFile({
        filename: path_1.default.join(env_1.path_config.logs, 'tensorexpert-dev-error-%DATE%.log'),
        format: winston_1.default.format.combine(uuidFormatter, winston_1.default.format.timestamp(), winston_1.default.format.json()),
        datePattern: 'YYYY-MM-DD',
        zippedArchive: true,
        maxSize: '20m',
        maxFiles: '30d',
        level: 'error',
    }));
    // Info file log with rotation
    transports.push(new winston_1.default.transports.DailyRotateFile({
        filename: path_1.default.join(env_1.path_config.logs, 'tensorexpert-dev-info-%DATE%.log'),
        format: winston_1.default.format.combine(uuidFormatter, winston_1.default.format.timestamp(), winston_1.default.format.json()),
        datePattern: 'YYYY-MM-DD',
        zippedArchive: true,
        maxSize: '20m',
        maxFiles: '30d',
        level: 'info',
    }));
}
// Create the logger with defined transports
var logger = winston_1.default.createLogger({
    defaultMeta: { service: 'agents', module: 'global' },
    levels: winston_1.default.config.syslog.levels,
    transports: transports,
});
// Create a stream for express middleware logging
exports.WinstonStream = function (module) { return ({
    write: function (message) {
        logger.debug(message, { module: module });
    },
}); };
var logFunctionFactory = function (level, defaultMeta) { return function (message, meta) {
    logger.log(level, message instanceof Error ? message.toString() : message, __assign(__assign(__assign({}, defaultMeta), { error: message instanceof Error ? message : undefined }), meta));
}; };
exports.WinstonModuleLog = function (module) { return ({
    emerg: logFunctionFactory('emerg', { module: module }),
    alert: logFunctionFactory('alert', { module: module }),
    crit: logFunctionFactory('crit', { module: module }),
    error: logFunctionFactory('error', { module: module }),
    warning: logFunctionFactory('warning', { module: module }),
    notice: logFunctionFactory('notice', { module: module }),
    info: logFunctionFactory('info', { module: module }),
    debug: logFunctionFactory('debug', { module: module }),
}); };
exports.default = logger;
