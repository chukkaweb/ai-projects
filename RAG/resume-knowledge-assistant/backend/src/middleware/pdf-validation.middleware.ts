import type { Request, Response, NextFunction } from "express";
import { fileTypeFromFile } from "file-type";
import fs from "node:fs/promises";

export const validatePdfSignature = async (
  req: Request,
  res: Response,
  next: NextFunction,
): Promise<void> => {
  if (!req.file) {
    res.status(400).json({
      success: false,
      message: "Please upload a PDF file",
    });
    return;
  }

  try {
    const detectedType = await fileTypeFromFile(req.file.path);

    if (detectedType?.mime !== "application/pdf") {
      await fs.unlink(req.file.path);

      res.status(400).json({
        success: false,
        message: "Invalid PDF content",
      });
      return;
    }

    next();
  } catch (error) {
    await fs.unlink(req.file.path).catch(() => undefined);
    next(error);
  }
};
