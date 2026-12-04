
import type { Request, Response } from "express";

export const getHealth = (
  req: Request,
  res: Response
): void => {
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
