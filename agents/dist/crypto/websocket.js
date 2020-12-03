"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.websocketAgent = void 0;
var ws_1 = __importDefault(require("ws"));
var winston_1 = require("../config/winston");
// Define module level logger
var logger = winston_1.WinstonModuleLog('crypto.websocket');
// Define interval for status check
var heartbeatInterval = 60000;
exports.websocketAgent = function (name, uri, handlers) {
    /**
     * Starts the agent websocket connection
     * @returns {() => void} function to stop the agent
     */
    logger.info(name + " agent starting...");
    var websocket = new ws_1.default(uri);
    var processedEntries = 0;
    var intervalProcessedEntries = 0;
    var statusInterval;
    var onInterval = function () {
        // Log status
        logger.info(name + " agent processed " + intervalProcessedEntries + "/" + processedEntries + " entries in the last " + heartbeatInterval / 1000 + " seconds");
        // If no processed in interval, close connection
        if (intervalProcessedEntries === 0) {
            websocket.close(1012); // close with service restart code
        }
        // Reset processed entries
        intervalProcessedEntries = 0;
    };
    // Define open handler
    var onOpenHandler = function () {
        // Run on open handler if defined
        if (handlers.onOpen)
            handlers.onOpen(websocket);
        else
            logger.info("Connection with " + name + " opened");
        // Define status interval for logging
        statusInterval = setInterval(onInterval, heartbeatInterval);
    };
    // Define message handler
    var onMessageHandler = function (data) {
        var msg = JSON.parse(data.toString());
        handlers.onMessage(msg, websocket);
        processedEntries += 1;
        intervalProcessedEntries += 1;
    };
    // Define close handler
    var onCloseHandler = function (code, reason) {
        if (statusInterval) {
            clearInterval(statusInterval);
            statusInterval = undefined;
        }
        if (handlers.onClose)
            handlers.onClose(code, reason, websocket);
        else
            logger.info("Connection with " + name + " closed (code " + code + " - " + (reason || 'no reason') + ")");
    };
    // Define error handler
    var onErrorHandler = function (err) {
        logger.error("An error occurred with " + name + " agent's websocket connection");
        logger.error(err);
    };
    // Set message handler
    websocket.on('open', onOpenHandler);
    websocket.on('message', onMessageHandler);
    websocket.on('close', onCloseHandler);
    websocket.on('error', onErrorHandler);
    websocket.on('unexpected-response', logger.warning);
    // Return function to stop agent
    var stop_agent = function () {
        return new Promise(function (resolve) {
            if (websocket) {
                websocket.on('close', function () {
                    logger.info("Agent connection " + name + " closed");
                    resolve();
                });
                websocket.close();
            }
            else {
                logger.info('No connection to close!');
                resolve();
            }
        });
    };
    return {
        socket: websocket,
        disconnect: stop_agent,
    };
};
