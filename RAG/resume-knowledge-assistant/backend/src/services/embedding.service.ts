interface OllamaEmbeddingResponse {
  model: string;
  embeddings: number[][];
}

export const generateEmbeddings = async (
  texts: string[],
): Promise<number[][]> => {
  if (!texts.length) {
    throw new Error("No text provided for embedding generation");
  }

  if (texts.some((text) => !text.trim())) {
    throw new Error("Embedding input cannot contain empty text");
  }

  const baseUrl = process.env.OLLAMA_BASE_URL || "http://localhost:11434";

  const model = process.env.OLLAMA_EMBEDDING_MODEL || "nomic-embed-text";

  const response = await fetch(`${baseUrl}/api/embed`, {
    // Ollama's embedding endpoint.
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model,
      input: texts, // sends the chunks to the model.
      truncate: false, // prevents silent truncation of oversized chunks.
    }),
    signal: AbortSignal.timeout(120000),
  });

  if (!response.ok) {
    const errorText = await response.text();

    throw new Error(
      `Ollama embedding failed (${response.status}): ${errorText}`,
    );
  }

  const result = (await response.json()) as OllamaEmbeddingResponse;

  if (!result.embeddings || result.embeddings.length !== texts.length) {
    throw new Error("Embedding count does not match input text count");
  }

  const dimensions = result.embeddings[0]?.length;

  if (
    !dimensions ||
    result.embeddings.some((embedding) => embedding.length !== dimensions)
  ) {
    throw new Error("Invalid embedding dimensions returned by Ollama");
  }

  return result.embeddings;
};
