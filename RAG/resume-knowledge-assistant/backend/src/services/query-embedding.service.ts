import { generateEmbeddings } from "./embedding.service.js";

export interface QueryEmbeddingResult {
  question: string;
  embedding: number[];
  dimensions: number;
  model: string;
}

export const generateQueryEmbedding = async (
  question: string
): Promise<QueryEmbeddingResult> => {
  const normalizedQuestion = question.trim();

  if (!normalizedQuestion) {
    throw new Error("Question cannot be empty");
  }

  const embeddings = await generateEmbeddings([
    normalizedQuestion
  ]);

  const embedding = embeddings[0];

  if (!embedding) {
    throw new Error("Failed to generate question embedding");
  }

  const model =
    process.env.OLLAMA_EMBEDDING_MODEL || "nomic-embed-text";

  return {
    question: normalizedQuestion,
    embedding,
    dimensions: embedding.length,
    model
  };
};