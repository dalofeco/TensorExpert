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
exports.AgentDisconnectError = exports.AgentMessageError = exports.AgentError = void 0;
var error_1 = require("./error");
/**
 *  Error definitions
 */
var AgentError = /** @class */ (function (_super) {
    __extends(AgentError, _super);
    function AgentError(message) {
        var _this = _super.call(this, message) || this;
        Object.setPrototypeOf(_this, AgentError.prototype);
        return _this;
    }
    return AgentError;
}(error_1.TEError));
exports.AgentError = AgentError;
var AgentMessageError = /** @class */ (function (_super) {
    __extends(AgentMessageError, _super);
    function AgentMessageError(message, rawMessage) {
        var _this = _super.call(this, message) || this;
        _this.rawMessage = JSON.stringify(rawMessage, null, 2);
        Object.setPrototypeOf(_this, AgentMessageError.prototype);
        return _this;
    }
    AgentMessageError.prototype.toString = function () {
        return this.message + " - " + this.rawMessage;
    };
    return AgentMessageError;
}(AgentError));
exports.AgentMessageError = AgentMessageError;
var AgentDisconnectError = /** @class */ (function (_super) {
    __extends(AgentDisconnectError, _super);
    function AgentDisconnectError(message) {
        var _this = _super.call(this, message) || this;
        Object.setPrototypeOf(_this, AgentDisconnectError.prototype);
        return _this;
    }
    return AgentDisconnectError;
}(AgentError));
exports.AgentDisconnectError = AgentDisconnectError;
