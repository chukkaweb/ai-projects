import mongoose, { Schema, type Document } from "mongoose";

export interface IUploadedDocument extends Document {
  originalName: string;
  storedName: string;
  mimeType: string;
  fileSize: number;
  totalPages: number;
  rawText: string;
  cleanedText: string;
  status: "uploaded" | "processed" | "chunked" | "embedded" | "failed";
  createdAt: Date;
  updatedAt: Date;
}

const documentSchema = new Schema<IUploadedDocument>(
  {
    originalName: {
      type: String,
      required: true,
    },
    storedName: {
      type: String,
      required: true,
    },
    mimeType: {
      type: String,
      required: true,
    },
    fileSize: {
      type: Number,
      required: true,
    },
    totalPages: {
      type: Number,
      required: true,
    },
    rawText: {
      type: String,
      required: true,
    },
    cleanedText: {
      type: String,
      required: true,
    },
    status: {
      type: String,
      enum: ["uploaded", "processed", "chunked", "embedded", "failed"],
      default: "processed",
    },
  },
  {
    timestamps: true,
  },
);

export const DocumentModel = mongoose.model<IUploadedDocument>(
  "Document",
  documentSchema
);