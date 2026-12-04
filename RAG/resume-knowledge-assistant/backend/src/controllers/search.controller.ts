import type { Request, Response, NextFunction } from "express";
import { generateQueryEmbedding } from "../services/query-embedding.service.js";

export const createQueryEmbedding = async (
  req: Request,
  res: Response,
  next: NextFunction
): Promise<void> => {
  try {
    const { question } = req.body;

    if (typeof question !== "string" || !question.trim()) {
      res.status(400).json({
        success: false,
        message: "Please provide a valid question"
      });
      return;
    }

    const result = await generateQueryEmbedding(question);

    res.status(200).json({
      success: true,
      message: "Question embedding generated successfully",
      data: {
        question: result.question,
        model: result.model,
        dimensions: result.dimensions,
        embeddingPreview: result.embedding.slice(0, 5)
      }
    });
  } catch (error) {
    next(error);
  }
};