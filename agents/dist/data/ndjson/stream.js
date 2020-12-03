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
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.getStream = exports.ndjsonManagedStream = exports.fileWriteStream = exports.closeAllStreams = exports.closeManagedStream = exports.removeManagedStream = exports.NdjsonError = void 0;
var fs_1 = __importDefault(require("fs"));
var path_1 = __importDefault(require("path"));
var zlib_1 = __importDefault(require("zlib"));
var stream_1 = __importDefault(require("stream"));
var env_1 = require("../../config/env");
var winston_1 = require("../../config/winston");
var error_1 = require("../../error");
// Define module logger
var logger = winston_1.WinstonModuleLog('data.ndjson.stream');
var NdjsonError = /** @class */ (function (_super) {
    __extends(NdjsonError, _super);
    function NdjsonError(message) {
        var _this = _super.call(this, message) || this;
        Object.setPrototypeOf(_this, NdjsonError.prototype);
        return _this;
    }
    return NdjsonError;
}(error_1.TEError));
exports.NdjsonError = NdjsonError;
// Define module tracked open streams
var managedStreams = {};
/**
 * Remove managed stream from module without closing
 * @param {string} name
 */
exports.removeManagedStream = function (name) {
    if (name && managedStreams[name]) {
        if (managedStreams[name].interval)
            clearInterval(managedStreams[name].interval);
        delete managedStreams[name];
    }
    else
        logger.debug("Stream " + name + " not found to remove");
};
/**
 * Close and remove managed stream from module tracked
 * @param {string} name
 */
exports.closeManagedStream = function (name) {
    if (!name || !managedStreams[name]) {
        logger.debug("Stream " + name + " not found to close");
        return Promise.resolve();
    }
    return managedStreams[name].close().then(function () {
        exports.removeManagedStream(name);
        logger.debug("Closed " + name + " stream");
    });
};
/**
 * Close all active ndjson streams
 */
exports.closeAllStreams = function () {
    return Promise.allSettled(Object.keys(managedStreams).map(exports.closeManagedStream));
};
/**
 * Create a file write stream to specified ndjson file
 * @param {string} filename - name of file to open
 * @returns {fs.WriteStream}
 */
exports.fileWriteStream = function (filename) {
    var filepath = path_1.default.join(env_1.path_config.ndjson_data, filename);
    var stream = fs_1.default.createWriteStream(filepath, { flags: 'a' });
    stream.on('open', function () {
        logger.debug("Opened " + filename + " stream");
    });
    stream.on('error', function (err) {
        logger.error('An error occurred with ndjson write stream', { error: err });
    });
    stream.on('close', function () {
        logger.debug(filename + " closed");
    });
    return stream;
};
/**
 * Create an ndjson managed stream to write into file
 * @param {string} filename  filename to open as ndjson
 * @returns {ManagedNdjsonStream}
 */
exports.ndjsonManagedStream = function (filename) {
    var fileStream = exports.fileWriteStream(filename);
    // Set interval to check for pulse
    var interval = setInterval(function () {
        // Clear interval if no stream found in store but found locally
        if (!managedStreams[filename] && interval)
            return clearInterval(interval);
        // If no heartbeats, remove stream
        if (managedStreams[filename].heartbeat === 0)
            return exports.closeManagedStream(filename);
        return undefined;
    }, 15000);
    // Define writeable stream for managed stream
    var stream = new stream_1.default.Writable({ objectMode: true });
    // Define managed stream
    var managedStream = {
        stream: stream,
        heartbeat: 0,
        interval: interval,
        close: function () {
            return new Promise(function (resolve, reject) {
                try {
                    stream.end(function () { return resolve(); });
                }
                catch (e) {
                    reject(e);
                }
            });
        },
    };
    // Define Gzip
    var gzip = zlib_1.default.createGzip();
    gzip.on('data', function (data) { return fileStream.write(data); });
    gzip.on('error', function (err) { return logger.error(err); });
    gzip.on('close', function () { return logger.info("Closed gzip stream for " + filename); });
    // Implement stream writing handler
    stream._write = function (chunk, _encoding, callback) {
        try {
            var jsonChunk = JSON.stringify(chunk);
            gzip.write(jsonChunk + "\n");
            managedStream.heartbeat += 1;
            callback();
        }
        catch (err) {
            callback(err);
        }
    };
    // On stream end, close file and remove references
    stream._final = function (callback) {
        try {
            gzip.on('close', function () {
                logger.info("Closed gzip stream for " + filename);
                fileStream.on('close', function () {
                    logger.info("Closed file stream for " + filename);
                    exports.removeManagedStream(filename);
                    callback();
                });
                fileStream.close();
            });
            gzip.close();
        }
        catch (err) {
            callback(err);
        }
    };
    return managedStream;
};
/**
 * Get a managed stream that stringifies JSON and writes
 * @param {string} filename - name of file to open
 */
exports.getStream = function (filename) {
    // Return managed stream if already created for file
    if (managedStreams[filename])
        return managedStreams[filename];
    // Define managed write stream
    var stream = exports.ndjsonManagedStream(filename);
    managedStreams[filename] = stream;
    return stream;
};
