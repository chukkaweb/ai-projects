import mongoose, { Schema, type Document } from "mongoose";

export interface ITextChunk extends Document {
  documentId: mongoose.Types.ObjectId;
  content: string;
  chunkIndex: number;
  startChar: number;
  endChar: number;
  createdAt: Date;
  updatedAt: Date;
  embedding?: number[];
  embeddingModel?: string;
  embeddingDimensions?: number;
}

const chunkSchema = new Schema<ITextChunk>(
  {
    documentId: {
      type: Schema.Types.ObjectId,
      ref: "Document",
      required: true,
      index: true,
    },

    content: {
      type: String,
      required: true,
    },

    chunkIndex: {
      type: Number,
      required: true,
    },

    startChar: {
      type: Number,
      required: true,
    },

    endChar: {
      type: Number,
      required: true,
    },
    embedding: {
      type: [Number],
      default: undefined,
    },
    embeddingModel: {
      type: String,
    },
    embeddingDimensions: {
      type: Number,
    },
  },
  {
    timestamps: true,
  },
);

// Prevent duplicate chunk indexes for the same document
chunkSchema.index(
  { documentId: 1, chunkIndex: 1 },
  { unique: true }
);

export const ChunkModel = mongoose.model<ITextChunk>(
  "Chunk",
  chunkSchema
);