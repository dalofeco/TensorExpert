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
exports.wait = exports.retryTasks = exports.retryTask = exports.mkdir = exports.mkdirp = void 0;
var fs_1 = __importDefault(require("fs"));
var winston_1 = require("./config/winston");
var logger = winston_1.WinstonModuleLog('utils');
// eslint-disable-next-line import/prefer-default-export
exports.mkdirp = function (path) {
    return new Promise(function (resolve, reject) {
        if (fs_1.default.existsSync(path))
            resolve();
        else
            fs_1.default.mkdir(path, { recursive: true }, function (err) {
                if (err)
                    reject(err);
                else
                    resolve();
            });
    });
};
exports.mkdir = function (path) {
    return new Promise(function (resolve, reject) {
        fs_1.default.mkdir(path, function (err) {
            if (err)
                reject(err);
            else
                resolve();
        });
    });
};
exports.retryTask = function (taskName, task, attempts, base_timeout, _attempt) {
    if (_attempt === void 0) { _attempt = 1; }
    return new Promise(function (resolve, reject) {
        if (_attempt >= attempts)
            reject(new Error("Task " + taskName + " failed " + _attempt + " times"));
        else {
            setTimeout(function () {
                try {
                    task().then(resolve);
                }
                catch (err) {
                    logger.warning("Task " + taskName + " failed; retrying in " + (base_timeout * Math.pow((_attempt + 1), 2)) / 1000 + "s");
                    exports.retryTask(taskName, task, attempts, _attempt).then(resolve).catch(reject);
                }
            }, base_timeout * Math.pow(_attempt, 2));
        }
    });
};
exports.retryTasks = function (taskName, tasks, attempts, base_timeout, _attempt) {
    if (_attempt === void 0) { _attempt = 1; }
    return __awaiter(void 0, void 0, void 0, function () {
        var i, err_1;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0:
                    i = 0;
                    _a.label = 1;
                case 1:
                    if (!(i < tasks.length)) return [3 /*break*/, 6];
                    _a.label = 2;
                case 2:
                    _a.trys.push([2, 4, , 5]);
                    // eslint-disable-next-line no-await-in-loop
                    return [4 /*yield*/, exports.retryTask(taskName, tasks[i], attempts, base_timeout)];
                case 3:
                    // eslint-disable-next-line no-await-in-loop
                    _a.sent();
                    return [3 /*break*/, 5];
                case 4:
                    err_1 = _a.sent();
                    logger.error("Task " + taskName + " failed; no longer trying again.");
                    return [3 /*break*/, 5];
                case 5:
                    i += 1;
                    return [3 /*break*/, 1];
                case 6: return [2 /*return*/];
            }
        });
    });
};
exports.wait = function (ms) {
    return new Promise(function (resolve) {
        setTimeout(resolve, ms);
    });
};
