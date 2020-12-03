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
var config = __importStar(require("./config/env"));
var winston_1 = require("./config/winston");
var manager_1 = require("./manager");
// Define module logger
var logger = winston_1.WinstonModuleLog('index');
// Main Entrypoint
if (require.main === module) {
    // Get action cli argument
    var action = process.argv.length > 2 ? process.argv[2] : 'all';
    var startFunc = void 0;
    // Switch agents based on action arg
    if (action === 'all') {
        startFunc = manager_1.startAgents;
    }
    else if (action === 'twitter') {
        startFunc = manager_1.startTwitterAgent;
    }
    else if (action === 'crypto') {
        startFunc = manager_1.startCryptoAgents;
    }
    else {
        logger.error("Error: Recieved no valid action! Got: " + action);
        process.exit(1);
    }
    var stop = function () {
        logger.info('Stopping tensorexpert agents...');
        return manager_1.stopAgents().then(function () {
            logger.info('Agents stopped');
            process.exit(0);
        });
    };
    process.on('SIGTERM', stop);
    process.on('SIGINT', stop);
    logger.info("Starting TensorExpert Agents v" + config.version);
    startFunc().catch(function (err) {
        logger.error('Caught an unhandled exception - stopping...', { error: err });
        manager_1.stopAgents()
            .then(function () { return process.exit(1); })
            .catch(logger.error);
    });
}
