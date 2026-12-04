import type { Request, Response, NextFunction } from "express";
import mongoose from "mongoose";

import { DocumentModel } from "../models/document.model.js";
import { ChunkModel } from "../models/chunk.model.js";
import { splitTextIntoChunks } from "../services/chunk.service.js";
import { generateEmbeddings } from "../services/embedding.service.js";

export const createDocumentChunks = async (
  req: Request,
  res: Response,
  next: NextFunction,
): Promise<void> => {
  try {
    const { id } = req.params;

    // 1. Validate document ID
    if (!mongoose.isValidObjectId(id)) {
      res.status(400).json({
        success: false,
        message: "Invalid document ID",
      });
      return;
    }

    // 2. Retrieve document from MongoDB
    const document = await DocumentModel.findById(id);

    if (!document) {
      res.status(404).json({
        success: false,
        message: "Document not found",
      });
      return;
    }

    // 3. Get cleaned text
    const cleanedText = document.cleanedText;

    if (!cleanedText?.trim()) {
      res.status(422).json({
        success: false,
        message: "No text available for chunking",
      });
      return;
    }

    // 4. Generate chunks
    const chunks = splitTextIntoChunks(cleanedText, 1000, 150);

    // 5. Remove previously generated chunks
    await ChunkModel.deleteMany({ documentId: document._id });

    // 6. Save new chunks in MongoDB
    const savedChunks = await ChunkModel.insertMany(
      chunks.map((chunk) => ({
        documentId: document._id,
        content: chunk.content,
        chunkIndex: chunk.chunkIndex,
        startChar: chunk.startChar,
        endChar: chunk.endChar,
      })),
    );

    // 7. Update document status
    document.status = "chunked";
    await document.save();

    res.status(201).json({
      success: true,
      message: "Document chunked successfully",
      data: {
        documentId: document._id.toString(),
        totalChunks: savedChunks.length,
      },
    });
  } catch (error) {
    next(error);
  }
};

export const getDocumentChunks = async (
  req: Request,
  res: Response,
  next: NextFunction,
): Promise<void> => {
  try {
    const { id } = req.params;

    if (!mongoose.isValidObjectId(id)) {
      res.status(400).json({
        success: false,
        message: "Invalid document ID",
      });
      return;
    }

    const document = await DocumentModel.findById(id);

    if (!document) {
      res.status(404).json({
        success: false,
        message: "Document not found",
      });
      return;
    }

    const chunks = await ChunkModel.find({
      documentId: id,
    }).sort({ chunkIndex: 1 });

    res.status(200).json({
      success: true,
      data: {
        documentId: id,
        totalChunks: chunks.length,
        chunks,
      },
    });
  } catch (error) {
    next(error);
  }
};

export const generateDocumentEmbeddings = async (
  req: Request,
  res: Response,
  next: NextFunction,
): Promise<void> => {
  try {
    const { id } = req.params;

    if (!mongoose.isValidObjectId(id)) {
      res.status(400).json({
        success: false,
        message: "Invalid document ID",
      });
      return;
    }

    const document = await DocumentModel.findById(id);

    if (!document) {
      res.status(404).json({
        success: false,
        message: "Document not found",
      });
      return;
    }

    const chunks = await ChunkModel.find({
      documentId: document._id,
    }).sort({ chunkIndex: 1 });

    if (!chunks.length) {
      res.status(404).json({
        success: false,
        message: "No chunks found for this document",
      });
      return;
    }

    const model = process.env.OLLAMA_EMBEDDING_MODEL || "nomic-embed-text";

    const batchSize = 50;
    let processedChunks = 0;
    let dimensions = 0;

    for (let i = 0; i < chunks.length; i += batchSize) {
      const batch = chunks.slice(i, i + batchSize);

      const texts = batch.map((chunk) => chunk.content);

      const embeddings = await generateEmbeddings(texts);

      dimensions = embeddings[0].length;

      const operations = batch.map((chunk, index) => ({
        updateOne: {
          filter: { _id: chunk._id },
          update: {
            $set: {
              embedding: embeddings[index],
              embeddingModel: model,
              embeddingDimensions: embeddings[index].length,
            },
          },
        },
      }));

      await ChunkModel.bulkWrite(operations);

      processedChunks += batch.length;
    }

    document.status = "embedded";
    await document.save();

    res.status(200).json({
      success: true,
      message: "Document embeddings generated successfully",
      data: {
        documentId: document._id.toString(),
        totalChunks: chunks.length,
        embeddedChunks: processedChunks,
        model,
        dimensions,
      },
    });
  } catch (error) {
    next(error);
  }
};