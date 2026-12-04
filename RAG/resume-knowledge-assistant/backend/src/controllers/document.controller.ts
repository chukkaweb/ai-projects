import type { Request, Response, NextFunction } from "express";
import { extractPdfText } from "../services/pdf.service.js";
import { DocumentModel } from "../models/document.model.js";
import mongoose from "mongoose";

export const uploadDocument = async (
  req: Request,
  res: Response,
  next: NextFunction,
): Promise<void> => {
  try {
    if (!req.file) {
      res.status(400).json({
        success: false,
        message: "Please upload a PDF file",
      });
      return;
    }

    // 1. Extract PDF text
    const result = await extractPdfText(req.file.path);

    if (!result.cleanedText) {
      res.status(422).json({
        success: false,
        message: "No readable text found in PDF",
      });
      return;
    }

    // 2. Save extracted information in MongoDB
    const savedDocument = await DocumentModel.create({
      originalName: req.file.originalname,
      storedName: req.file.filename,
      mimeType: req.file.mimetype,
      fileSize: req.file.size,
      totalPages: result.totalPages,
      rawText: result.rawText,
      cleanedText: result.cleanedText,
      status: "processed",
    });

    // 3. Return saved document information
    res.status(201).json({
      success: true,
      message: "PDF uploaded and saved successfully",
      data: {
        id: savedDocument._id,
        filename: savedDocument.originalName,
        totalPages: savedDocument.totalPages,
        totalCharacters: result.totalCharacters,
        status: savedDocument.status,
      },
    });
  } catch (error) {
    next(error);
  }
};

export const getDocumentById = async (
  req: Request,
  res: Response,
  next: NextFunction,
): Promise<void> => {
  try {
    const { id } = req.params;

    // Step 1: Validate MongoDB ObjectId
    if (!mongoose.isValidObjectId(id)) {
      res.status(400).json({
        success: false,
        message: "Invalid document ID",
      });
      return;
    }

    // Step 2: Retrieve document from MongoDB
    const document = await DocumentModel.findById(id).select("-rawText");

    // Step 3: Check whether document exists
    if (!document) {
      res.status(404).json({
        success: false,
        message: "Document not found",
      });
      return;
    }

    // Step 4: Return document
    res.status(200).json({
      success: true,
      data: {
        id: document._id.toString(),
        originalName: document.originalName,
        storedName: document.storedName,
        fileSize: document.fileSize,
        totalPages: document.totalPages,
        cleanedText: document.cleanedText,
        status: document.status,
        createdAt: document.createdAt,
      },
    });
  } catch (error) {
    next(error);
  }
};