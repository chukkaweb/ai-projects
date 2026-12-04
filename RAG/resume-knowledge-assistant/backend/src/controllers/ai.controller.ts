
import type { Request, Response, NextFunction } from "express";
import { generateAIResponse } from "../services/claude.service.js";

export const askAI = async (
  req: Request,
  res: Response,
  next: NextFunction
): Promise<void> => {
  try {
    console.log("1. AI API request received");
    const { prompt } = req.body as { prompt?: string };

    if (!prompt || typeof prompt !== "string" || !prompt.trim()) {
      res.status(400).json({
        success: false,
        message: "Prompt is required"
      });
      return;
    }

    if (prompt.length > 10000) {
      res.status(400).json({
        success: false,
        message: "Prompt must not exceed 10000 characters"
      });
      return;
    }
 
    const answer = await generateAIResponse(prompt.trim());

    res.status(200).json({
      success: true,
      data: { answer }
    });
    console.log("4. Response sent to frontend");
  } catch (error) {
    console.error("AI controller error:", error);
    next(error);
  }
};
