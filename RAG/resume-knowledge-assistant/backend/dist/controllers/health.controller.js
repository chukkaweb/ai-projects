"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.getHealth = void 0;
const getHealth = (req, res) => {
    res.status(200).json({
        success: true,
        message: "Resume Knowledge Assistant API is running",
        data: {
            status: "healthy",
            environment: process.env.NODE_ENV,
            timestamp: new Date().toISOString()
        }
    });
};
exports.getHealth = getHealth;
