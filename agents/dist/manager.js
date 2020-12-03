"use strict";
var __awaiter = (this && this.__awaiter) || function (thisArg, _arguments, P, generator) {
    function adopt(value) { return value instanceof P ? value : new P(function (resolve) { resolve(value); }); }
    return new (P || (P = Promise))(function (resolve, reject) {
        function fulfilled(value) { try { step(generator.next(value)); } catch (e) { reject(e); } }
        function rejected(value) { try { step(generator["throw"](value)); } catch (e) { reject(e); } }
        function step(result) { result.done ? resolve(result.value) : adopt(result.value).then(fulfilled, rejected); }
        step((generator = generator.apply(thisArg, _arguments || [])).next());
    });
};
var __generator = (this && this.__generator) || function (thisArg, body) {
    var _ = { label: 0, sent: function() { if (t[0] & 1) throw t[1]; return t[1]; }, trys: [], ops: [] }, f, y, t, g;
    return g = { next: verb(0), "throw": verb(1), "return": verb(2) }, typeof Symbol === "function" && (g[Symbol.iterator] = function() { return this; }), g;
    function verb(n) { return function (v) { return step([n, v]); }; }
    function step(op) {
        if (f) throw new TypeError("Generator is already executing.");
        while (_) try {
            if (f = 1, y && (t = op[0] & 2 ? y["return"] : op[0] ? y["throw"] || ((t = y["return"]) && t.call(y), 0) : y.next) && !(t = t.call(y, op[1])).done) return t;
            if (y = 0, t) op = [op[0] & 2, t.value];
            switch (op[0]) {
                case 0: case 1: t = op; break;
                case 4: _.label++; return { value: op[1], done: false };
                case 5: _.label++; y = op[1]; op = [0]; continue;
                case 7: op = _.ops.pop(); _.trys.pop(); continue;
                default:
                    if (!(t = _.trys, t = t.length > 0 && t[t.length - 1]) && (op[0] === 6 || op[0] === 2)) { _ = 0; continue; }
                    if (op[0] === 3 && (!t || (op[1] > t[0] && op[1] < t[3]))) { _.label = op[1]; break; }
                    if (op[0] === 6 && _.label < t[1]) { _.label = t[1]; t = op; break; }
                    if (t && _.label < t[2]) { _.label = t[2]; _.ops.push(op); break; }
                    if (t[2]) _.ops.pop();
                    _.trys.pop(); continue;
            }
            op = body.call(thisArg, _);
        } catch (e) { op = [6, e]; y = 0; } finally { f = t = 0; }
        if (op[0] & 5) throw op[1]; return { value: op[0] ? op[1] : void 0, done: true };
    }
};
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.stopAgents = exports.startTwitterAgent = exports.startCryptoAgents = exports.startAgents = void 0;
var winston_1 = require("./config/winston");
var binance_1 = __importDefault(require("./crypto/binance"));
var subscribe_1 = __importDefault(require("./crypto/coinbase/subscribe"));
var agent_1 = require("./twitter/agent");
var utils_1 = require("./utils");
var COINBASE_AGENT_CONFIG = {
    name: 'coinbase',
    generator: subscribe_1.default,
};
var BINANCE_AGENT_CONFIG = {
    name: 'binance',
    generator: binance_1.default,
};
var TWITTER_FILTER_AGENT_CONFIG = {
    name: 'twitter-filter',
    generator: agent_1.filteredTwitterAgent,
};
var TWITTER_SAMPLE_AGENT_CONFIG = {
    name: 'twitter-sample',
    generator: agent_1.sampledTwitterAgent,
};
var DEFAULT_AGENT_CONFIGS = [
    COINBASE_AGENT_CONFIG,
    BINANCE_AGENT_CONFIG,
    TWITTER_FILTER_AGENT_CONFIG,
    TWITTER_SAMPLE_AGENT_CONFIG,
];
var logger = winston_1.WinstonModuleLog('manager');
// Keep track of started agents for auto stopping
var managedAgents = {};
// Active state for auto restarts
var active = false;
var is_active = function () { return active; };
/**
 * Start agent provided in parameter generator
 * @param { AgentGenerator } agentGenerator
 * @returns { Promise<Agent> }
 */
var startAgent = function (config) { return __awaiter(void 0, void 0, void 0, function () {
    var restartPolicy, connected, onClose, managedAgent, err_1;
    return __generator(this, function (_a) {
        switch (_a.label) {
            case 0:
                if (Object.keys(managedAgents).includes(config.name))
                    delete managedAgents[config.name];
                restartPolicy = {
                    type: 'exponential',
                    maxAttempts: 20,
                    attempts: 0,
                    connected: false,
                };
                connected = false;
                _a.label = 1;
            case 1:
                if (!(!connected && restartPolicy.attempts < restartPolicy.maxAttempts && active)) return [3 /*break*/, 7];
                // eslint-disable-next-line no-await-in-loop
                return [4 /*yield*/, utils_1.wait(Math.pow(2, restartPolicy.attempts) * 5000)];
            case 2:
                // eslint-disable-next-line no-await-in-loop
                _a.sent();
                _a.label = 3;
            case 3:
                _a.trys.push([3, 5, , 6]);
                onClose = function () {
                    delete managedAgents[config.name];
                    if (is_active()) {
                        logger.info("Agent " + config.name + " closed; scheduling agent restart");
                        setTimeout(function () { return startAgent(config); }, 5000);
                    }
                    else {
                        logger.info("Agent " + config.name + " closed");
                    }
                };
                return [4 /*yield*/, config.generator({ onClose: onClose })];
            case 4:
                managedAgent = _a.sent();
                connected = true;
                managedAgents[config.name] = managedAgent;
                return [3 /*break*/, 6];
            case 5:
                err_1 = _a.sent();
                logger.info("Connection for " + config.name + " failed... (Attempt " + restartPolicy.attempts + "/" + restartPolicy.maxAttempts + ") Retrying in " + Math.pow(2, restartPolicy.attempts) * 5000 + " seconds.");
                logger.debug("Connection for " + config.name + " failed due to error", { error: err_1 });
                restartPolicy.attempts += 1;
                return [3 /*break*/, 6];
            case 6: return [3 /*break*/, 1];
            case 7:
                if (connected)
                    logger.debug("Agent " + config.name + " has established connection");
                if (restartPolicy.attempts >= restartPolicy.maxAttempts)
                    logger.error("Agent " + config.name + " exceeded the maximum amount of retries");
                return [2 /*return*/];
        }
    });
}); };
/**
 * Start agents provided in parameters or default configuration
 * @param {AgentGenerator[]} agentGeneratorsArg <optional> specify agent generators to start
 * @returns { Promise<Agent> }
 */
exports.startAgents = function (configs) {
    if (configs === void 0) { configs = DEFAULT_AGENT_CONFIGS; }
    active = true;
    var agentPromises = configs.map(startAgent);
    return Promise.all(agentPromises).then(function (agents) {
        logger.info("Started " + agents.length + " agents");
    });
};
exports.startCryptoAgents = function () {
    logger.info('Starting crypto agents');
    active = true;
    return exports.startAgents([COINBASE_AGENT_CONFIG, BINANCE_AGENT_CONFIG]);
};
exports.startTwitterAgent = function () {
    logger.info('Starting twitter agent');
    active = true;
    return exports.startAgents([TWITTER_FILTER_AGENT_CONFIG, TWITTER_SAMPLE_AGENT_CONFIG]);
};
exports.stopAgents = function () {
    logger.info("Stopping " + Object.keys(managedAgents).length + " active agents");
    active = false;
    return Promise.all(Object.entries(managedAgents).map(function (_a) {
        var name = _a[0], agent = _a[1];
        return agent.disconnect().then(function () {
            logger.info("Stopped " + name + " agent");
            delete managedAgents[name];
        });
    })).then(function () { return logger.info('Stopped all agents'); });
};
