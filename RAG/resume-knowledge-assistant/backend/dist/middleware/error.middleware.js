"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.errorHandler = exports.notFound = exports.HttpError = void 0;
const config_1 = require("../config");
class HttpError extends Error {
    statusCode;
    constructor(statusCode, message) {
        super(message);
        this.statusCode = statusCode;
    }
}
exports.HttpError = HttpError;
const notFound = (req, _res, next) => {
    next(new HttpError(404, `Not found: ${req.method} ${req.originalUrl}`));
};
exports.notFound = notFound;
const errorHandler = (err, _req, res, _next) => {
    const statusCode = err.statusCode || 500;
    res.status(statusCode).json({
        error: err.message || "Internal Server Error",
        ...(config_1.config.nodeEnv === "development" && { stack: err.stack }),
    });
};
exports.errorHandler = errorHandler;
