"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.default = (function (wait) {
    return new Promise(function (resolve) {
        setTimeout(resolve, wait);
    });
});
